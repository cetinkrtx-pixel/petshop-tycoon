extends Node

## Autoload `Economy`. Currency, pricing, upgrades, unlocks and the save file.
##
## Idle-game maths lives here and nowhere else, so balance is one file to read
## and one file to tune.
##
## **Costs grow geometrically, income grows linearly per purchase.** That is
## the standard idle shape and it is what produces the loop the genre runs on:
## each upgrade is affordable soon after the last, but never trivially, so the
## player is always a short wait from the next decision. A linear cost curve
## makes the game trivial by the tenth purchase; an exponential income curve
## makes it unplayable by the twentieth.
##
## **Money is a float, not an int.** Idle games routinely pass 2^53; the point
## where float64 loses integer precision is around 9e15, which this reaches
## only in the very late game, and by then a rounding error of one coin in a
## quadrillion is invisible. Using int64 instead would overflow hard at 9.2e18.

signal coins_changed(amount: float)
signal gems_changed(amount: int)
signal tier_changed(index: int)
signal pet_sold(pet_id: String, price: float)
signal upgrade_bought(kind: String, level: int)

const SAVE_PATH := "user://save.cfg"
const SAVE_VERSION := 1

## Seconds of offline progress credited on return, without the warehouse
## entitlement. Capping this is what stops a player from closing the app for a
## month and skipping the entire mid-game.
const OFFLINE_CAP_SEC := 3 * 3600
const OFFLINE_CAP_SEC_PREMIUM := 12 * 3600
## Offline earns less than active play, or there is no reason to play actively.
const OFFLINE_RATE := 0.45

var coins: float = 250.0:
	set(v):
		coins = maxf(0.0, v)
		coins_changed.emit(coins)

var gems: int = 0:
	set(v):
		gems = maxi(0, v)
		gems_changed.emit(gems)

var tier_index: int = 0:
	set(v):
		var clamped := clampi(v, 0, Catalog.TIERS.size() - 1)
		if clamped == tier_index:
			return
		tier_index = clamped
		tier_changed.emit(tier_index)

var upgrades := {"speed": 0, "capacity": 0, "income": 0, "staff": 0}
var owned_pets: Array[String] = []
var entitlements: Array[String] = []

var total_earned: float = 0.0
var customers_served: int = 0
var _last_seen_unix: int = 0


## Seconds between autosaves. Sales happen several times a minute and saving on
## every one would hammer the filesystem; saving only on upgrades — which is
## where this started — loses everything a player earned between them.
const AUTOSAVE_SEC := 20.0

var _save_timer := 0.0


func _ready() -> void:
	load_game()


func _process(delta: float) -> void:
	_save_timer += delta
	if _save_timer >= AUTOSAVE_SEC:
		_save_timer = 0.0
		save_game()


func _notification(what: int) -> void:
	# On Android the process can be killed without warning once it is
	# backgrounded, so PAUSED is the last reliable moment to write.
	match what:
		NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_PAUSED, \
		NOTIFICATION_WM_GO_BACK_REQUEST, NOTIFICATION_PREDELETE:
			save_game()


# ---------------------------------------------------------------------------
# Pricing
# ---------------------------------------------------------------------------

const UPGRADE_BASE := {"speed": 120.0, "capacity": 200.0,
					   "income": 350.0, "staff": 800.0}
const UPGRADE_GROWTH := {"speed": 1.17, "capacity": 1.21,
						 "income": 1.26, "staff": 1.34}
const UPGRADE_CAP := 200


func upgrade_cost(kind: String) -> float:
	var level: int = upgrades.get(kind, 0)
	return UPGRADE_BASE[kind] * pow(UPGRADE_GROWTH[kind], level)


func can_afford_upgrade(kind: String) -> bool:
	return upgrades.get(kind, 0) < UPGRADE_CAP and coins >= upgrade_cost(kind)


func buy_upgrade(kind: String) -> bool:
	if not can_afford_upgrade(kind):
		return false
	coins -= upgrade_cost(kind)
	upgrades[kind] = upgrades.get(kind, 0) + 1
	upgrade_bought.emit(kind, upgrades[kind])
	save_game()
	return true


## Multiplier applied to every sale. Each `income` level adds 12% of base,
## which compounds with the tier multiplier but not with itself.
func income_multiplier() -> float:
	return (1.0 + 0.12 * upgrades.get("income", 0)) * tier_multiplier()


func tier_multiplier() -> float:
	return pow(3.4, tier_index)


## Customers served per second at full staffing.
func service_rate() -> float:
	return 0.35 * (1.0 + 0.09 * upgrades.get("speed", 0))


## Most expensive pet a customer will buy at each tier.
##
## Explicit values, not a formula. The first attempt used `250 * 8^tier`, which
## gives 250 at tier 0 — below the 350-coin cheapest pet. The filter came back
## empty, the "no pets available" fallback handed back the *entire* roster, and
## a neighbourhood shop started selling the 7.5M mythic firebird. A table is
## harder to get subtly wrong than a curve.
const PET_PRICE_CAP := [2_000.0, 20_000.0, 220_000.0, 1.0e18]


func pet_price_cap() -> float:
	return PET_PRICE_CAP[clampi(tier_index, 0, PET_PRICE_CAP.size() - 1)]


## Pets this shop can stock. Single definition — the simulation, the scene
## dressing and the offline calculation all read it, and they were each
## carrying their own copy.
func available_pets() -> Array:
	var cap := pet_price_cap()
	var pool := Catalog.PETS.filter(func(p): return float(p["price"]) <= cap)
	return pool if not pool.is_empty() else [Catalog.PETS[0]]


func customer_capacity() -> int:
	return 3 + upgrades.get("capacity", 0) / 2 + tier_index * 2


func staff_count() -> int:
	return mini(1 + upgrades.get("staff", 0),
		Catalog.STATIONS.get(Catalog.tier(tier_index)["key"], []).size())


# ---------------------------------------------------------------------------
# Sales
# ---------------------------------------------------------------------------

func sale_price(pet_data: Dictionary) -> float:
	return float(pet_data["price"]) * income_multiplier()


func sell_pet(pet_data: Dictionary) -> float:
	var price := sale_price(pet_data)
	coins += price
	total_earned += price
	customers_served += 1
	pet_sold.emit(pet_data["id"], price)
	return price


# ---------------------------------------------------------------------------
# Tier progression
# ---------------------------------------------------------------------------

func next_tier_cost() -> float:
	var nxt := tier_index + 1
	if nxt >= Catalog.TIERS.size():
		return -1.0
	return float(Catalog.TIERS[nxt]["unlock"])


func can_upgrade_tier() -> bool:
	var cost := next_tier_cost()
	return cost > 0.0 and coins >= cost


func upgrade_tier() -> bool:
	if not can_upgrade_tier():
		return false
	coins -= next_tier_cost()
	tier_index += 1
	save_game()
	return true


# ---------------------------------------------------------------------------
# Offline progress
# ---------------------------------------------------------------------------

func offline_cap() -> int:
	return OFFLINE_CAP_SEC_PREMIUM if has_entitlement("warehouse_contract") \
		else OFFLINE_CAP_SEC


func claim_offline() -> float:
	if _last_seen_unix <= 0:
		return 0.0
	var elapsed := mini(Time.get_unix_time_from_system() - _last_seen_unix,
		offline_cap())
	if elapsed <= 30:
		return 0.0
	# Value one average customer at the median stockable pet price.
	var pool := available_pets()
	var median: float = float(pool[pool.size() / 2]["price"])
	var earned := elapsed * service_rate() * median * income_multiplier() \
		* OFFLINE_RATE
	coins += earned
	total_earned += earned
	return earned


# ---------------------------------------------------------------------------
# Entitlements (see iap.gd)
# ---------------------------------------------------------------------------

func has_entitlement(sku: String) -> bool:
	return sku in entitlements


func grant_entitlement(sku: String) -> void:
	if sku not in entitlements:
		entitlements.append(sku)
		save_game()


# ---------------------------------------------------------------------------
# Save / load
# ---------------------------------------------------------------------------

func save_game() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("meta", "version", SAVE_VERSION)
	cfg.set_value("meta", "last_seen", Time.get_unix_time_from_system())
	cfg.set_value("wallet", "coins", coins)
	cfg.set_value("wallet", "gems", gems)
	cfg.set_value("shop", "tier", tier_index)
	cfg.set_value("shop", "upgrades", upgrades)
	cfg.set_value("shop", "owned_pets", owned_pets)
	cfg.set_value("shop", "entitlements", entitlements)
	cfg.set_value("stats", "total_earned", total_earned)
	cfg.set_value("stats", "customers_served", customers_served)
	cfg.save(SAVE_PATH)


func load_game() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) != OK:
		_last_seen_unix = 0
		return
	var version: int = cfg.get_value("meta", "version", 0)
	if version > SAVE_VERSION:
		# A save from a newer build. Refusing to load is the safe move —
		# silently reading it would drop fields the player paid for.
		push_warning("Save version %d is newer than %d; starting fresh."
			% [version, SAVE_VERSION])
		return

	coins = cfg.get_value("wallet", "coins", 250.0)
	gems = cfg.get_value("wallet", "gems", 0)
	tier_index = cfg.get_value("shop", "tier", 0)
	var saved: Dictionary = cfg.get_value("shop", "upgrades", {})
	for k in upgrades.keys():
		upgrades[k] = saved.get(k, 0)
	owned_pets.assign(cfg.get_value("shop", "owned_pets", []))
	entitlements.assign(cfg.get_value("shop", "entitlements", []))
	total_earned = cfg.get_value("stats", "total_earned", 0.0)
	customers_served = cfg.get_value("stats", "customers_served", 0)
	_last_seen_unix = cfg.get_value("meta", "last_seen", 0)


func reset() -> void:
	coins = 250.0
	gems = 0
	tier_index = 0
	for k in upgrades:
		upgrades[k] = 0
	owned_pets.clear()
	total_earned = 0.0
	customers_served = 0
	save_game()


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

const SUFFIXES := ["", "K", "M", "B", "T", "aa", "ab", "ac", "ad", "ae"]


## Short-scale abbreviation. An idle game shows numbers past a trillion within
## an hour, and "1.24aa" is readable where 1240000000000000 is not.
static func fmt(amount: float) -> String:
	if amount < 1000.0:
		return "%d" % int(amount)
	var tier := 0
	var v := amount
	while v >= 1000.0 and tier < SUFFIXES.size() - 1:
		v /= 1000.0
		tier += 1
	if v < 10.0:
		return "%.2f%s" % [v, SUFFIXES[tier]]
	if v < 100.0:
		return "%.1f%s" % [v, SUFFIXES[tier]]
	return "%d%s" % [int(v), SUFFIXES[tier]]
