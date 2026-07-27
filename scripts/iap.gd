extends Node

## Autoload `IAP`. In-app purchase catalogue and the boundary to real billing.
##
## **This does not charge anyone money.** Godot ships no built-in billing;
## Google Play Billing needs the `GodotGooglePlayBilling` Android plugin and a
## real Gradle build (`gradle_build/use_gradle_build=true`), and App Store
## purchases need the equivalent iOS plugin plus an Apple account. Neither is
## installed here.
##
## What *is* here is the layer that has to exist either way: the SKU
## catalogue, the entitlement rules, and a single `purchase()` entry point that
## the UI calls. Swapping the stub for the real plugin means implementing
## `_begin_purchase()` and `_restore()` against it — nothing above this file
## changes.
##
## The stub grants purchases immediately when `OS.is_debug_build()` and refuses
## otherwise, so a release build cannot accidentally hand out paid content
## because someone forgot to wire the plugin.

signal purchase_completed(sku: String)
signal purchase_failed(sku: String, reason: String)
signal products_ready

enum Kind { CONSUMABLE, ENTITLEMENT }

## SKUs must match the product ids configured in Play Console / App Store
## Connect exactly, or the store returns them as unavailable.
const PRODUCTS := {
	"coins_handful": {"kind": Kind.CONSUMABLE, "title": "Kasa Çekmecesi",
		"subtitle": "Hızlı bir başlangıç", "coins": 250_000.0, "gems": 0},
	"coins_bag": {"kind": Kind.CONSUMABLE, "title": "Para Çantası",
		"subtitle": "En çok tercih edilen", "coins": 1_500_000.0, "gems": 0,
		"badge": "POPÜLER"},
	"coins_safe": {"kind": Kind.CONSUMABLE, "title": "Çelik Kasa",
		"subtitle": "Ciddi büyüme", "coins": 9_000_000.0, "gems": 0},
	"coins_vault": {"kind": Kind.CONSUMABLE, "title": "Banka Kasası",
		"subtitle": "En iyi değer", "coins": 60_000_000.0, "gems": 0,
		"badge": "EN İYİ DEĞER"},
	"gems_small": {"kind": Kind.CONSUMABLE, "title": "80 Elmas",
		"subtitle": "Kozmetik için", "coins": 0.0, "gems": 80},
	"gems_medium": {"kind": Kind.CONSUMABLE, "title": "500 Elmas",
		"subtitle": "+12% bonus", "coins": 0.0, "gems": 500},
	"gems_large": {"kind": Kind.CONSUMABLE, "title": "1400 Elmas",
		"subtitle": "+25% bonus", "coins": 0.0, "gems": 1400,
		"badge": "POPÜLER"},
	"no_ads_pack": {"kind": Kind.ENTITLEMENT, "title": "Reklamsız Paket",
		"subtitle": "Banner ve geçiş reklamları kalkar", "coins": 0.0,
		"gems": 0, "badge": "KALICI"},
	"warehouse_contract": {"kind": Kind.ENTITLEMENT, "title": "Depo Sözleşmesi",
		"subtitle": "Çevrimdışı biriktirme 3 saatten 12 saate çıkar",
		"coins": 0.0, "gems": 0},
	"season_pass_premium": {"kind": Kind.ENTITLEMENT,
		"title": "Sezon Bileti — Premium",
		"subtitle": "Premium şeridin 50 ödülünü açar", "coins": 0.0, "gems": 0},
}

var available: bool = false
var _pending: String = ""


func _ready() -> void:
	_connect_store()


func _connect_store() -> void:
	# Real implementation: look up the billing singleton, connect its signals,
	# query the SKU details, then set `available = true` and emit
	# products_ready. Deliberately not faked — a stub that reports itself as a
	# working store is how unpurchasable products ship.
	if Engine.has_singleton("GodotGooglePlayBilling"):
		push_warning("IAP: billing plugin present but not wired. "
			+ "See docs/MOBILE_BUILD.md.")
	available = false
	products_ready.emit()


func product(sku: String) -> Dictionary:
	return PRODUCTS.get(sku, {})


func products_of(kind: int) -> Array:
	var out: Array = []
	for sku in PRODUCTS:
		if PRODUCTS[sku]["kind"] == kind:
			out.append(sku)
	return out


func owns(sku: String) -> bool:
	return Economy.has_entitlement(sku)


## Entry point for the UI. Never call `_grant()` directly — going through here
## is what guarantees a purchase is validated before anything is credited.
func purchase(sku: String) -> void:
	if not PRODUCTS.has(sku):
		purchase_failed.emit(sku, "unknown_sku")
		return
	if PRODUCTS[sku]["kind"] == Kind.ENTITLEMENT and owns(sku):
		purchase_failed.emit(sku, "already_owned")
		return
	_pending = sku
	_begin_purchase(sku)


func _begin_purchase(sku: String) -> void:
	if not available:
		if OS.is_debug_build():
			# Debug convenience so the shop UI is testable without a store.
			push_warning("IAP: no billing backend; granting '%s' (debug only)"
				% sku)
			_grant(sku)
		else:
			purchase_failed.emit(sku, "store_unavailable")
		return
	# Real implementation goes here.
	purchase_failed.emit(sku, "not_implemented")


func restore() -> void:
	## Entitlements must be restorable after a reinstall — Apple rejects
	## submissions without it, and Google expects it.
	if not available:
		purchase_failed.emit("", "store_unavailable")
		return
	purchase_failed.emit("", "not_implemented")


func _grant(sku: String) -> void:
	var p: Dictionary = PRODUCTS[sku]
	if p["kind"] == Kind.ENTITLEMENT:
		Economy.grant_entitlement(sku)
	else:
		if p["coins"] > 0.0:
			Economy.coins += p["coins"]
		if p["gems"] > 0:
			Economy.gems += p["gems"]
		Economy.save_game()
	_pending = ""
	Audio.ui("purchase")
	purchase_completed.emit(sku)
