class_name Simulation
extends Node3D

## Customer flow and staff service. The thing that makes the shop a game.
##
## Customers run a small state machine:
##
##     ENTER -> BROWSE -> QUEUE -> PAY -> LEAVE
##
## Each state owns a position, an animation clip and an exit condition, so
## adding a state means adding one row to `_STATE` rather than editing five
## `if` chains.
##
## **Spawn rate is capped by staff, not by a timer alone.** An idle game whose
## queue can grow without bound just shows the player a wall of angry
## customers; capping arrivals at what the shop can serve means an upgrade
## visibly changes the room, which is the feedback the whole loop depends on.
##
## Customers are pooled. Instantiating a skinned GLB mid-frame costs a visible
## hitch on a phone, and this spawns one every couple of seconds forever.

signal customer_paid(price: float)

enum State { ENTER, BROWSE, QUEUE, PAY, LEAVE }

const _CLIP := {
	State.ENTER: "walk",
	State.BROWSE: "look_around",
	State.QUEUE: "idle",
	State.PAY: "pay",
	State.LEAVE: "leave",
}

## Seconds each state lasts. QUEUE has no duration — it ends when the customer
## reaches the front and a member of staff is free.
const _DURATION := {
	State.ENTER: 2.2,
	State.BROWSE: 3.4,
	State.PAY: 1.6,
	State.LEAVE: 2.6,
}

const WALK_SPEED := 1.15
const POOL_SIZE := 8

class Customer:
	var view: PetView
	var state: int = State.ENTER
	var timer: float = 0.0
	var target: Vector3
	var pet: Dictionary
	var active: bool = false

var _pool: Array[Customer] = []
var _room := Vector2(7.0, 5.0)
var _tier_key := "small"
var _spawn_timer := 0.0
var _queue: Array[Customer] = []
var _serve_progress := 0.0

@onready var _content: Node3D = self


func configure(tier_key: String, room: Vector2) -> void:
	_tier_key = tier_key
	_room = room
	for c in _pool:
		_retire(c)


func _ready() -> void:
	var roles := Catalog.CHARACTERS.filter(func(c): return c["role"] == "customer")
	if roles.is_empty():
		push_warning("Simulation: no customer characters in catalog")
		return
	for i in POOL_SIZE:
		var c := Customer.new()
		c.view = PetView.new()
		c.view.pet_id = roles[i % roles.size()]["id"]
		c.view.visible = false
		add_child(c.view)
		_pool.append(c)


# ---------------------------------------------------------------------------
# Spawning
# ---------------------------------------------------------------------------

func _spawn_interval() -> float:
	# Faster with tier and with the speed upgrade, floored so a maxed shop is
	# busy rather than strobing.
	var base := 3.6 / (1.0 + 0.35 * Economy.tier_index)
	return maxf(0.55, base / (1.0 + 0.06 * Economy.upgrades.get("speed", 0)))


func _active_count() -> int:
	var n := 0
	for c in _pool:
		if c.active:
			n += 1
	return n


func _spawn() -> void:
	if _active_count() >= mini(Economy.customer_capacity(), POOL_SIZE):
		return
	var free: Customer = null
	for c in _pool:
		if not c.active:
			free = c
			break
	if free == null:
		return

	var pool := Economy.available_pets()
	free.pet = pool[randi() % pool.size()]

	free.active = true
	free.state = State.ENTER
	free.timer = 0.0
	free.view.visible = true
	# Enter from the open (camera) side of the room.
	free.view.position = _world(randf_range(-0.25, 0.25), -0.62)
	free.target = _browse_spot()
	free.view.play(_CLIP[State.ENTER])


## Normalised room coordinates -> world, using the same axis convention as
## ShopScene: +z is the back wall in catalog space, which glTF's Y-up export
## puts at -Z in Godot.
func _world(nx: float, nz: float) -> Vector3:
	return Vector3(nx * _room.x, 0.0, -nz * _room.y)


func _browse_spot() -> Vector3:
	var spots: Array = Catalog.PET_SPOTS.get(_tier_key, [])
	if spots.is_empty():
		return Vector3.ZERO
	var s: Vector2 = spots[randi() % spots.size()]
	# Stand in front of the display, not inside it — one metre toward the open
	# side, which after the axis flip is a *smaller* normalised z.
	return _world(s.x, s.y) + Vector3(0.0, 0.0, 0.9)


func _counter_spot() -> Vector3:
	var st: Array = Catalog.STATIONS.get(_tier_key, [])
	if st.is_empty():
		return _world(0.0, -0.2)
	var s: Dictionary = st[0]
	return _world(float(s["x"]), float(s["z"])) + Vector3(0.0, 0.0, -0.9)


func _exit_spot() -> Vector3:
	return _world(randf_range(-0.3, 0.3), -0.75)


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------

func _process(delta: float) -> void:
	_spawn_timer -= delta
	if _spawn_timer <= 0.0:
		_spawn_timer = _spawn_interval()
		_spawn()

	for c in _pool:
		if c.active:
			_advance(c, delta)

	_serve(delta)


func _advance(c: Customer, delta: float) -> void:
	c.timer += delta
	_move_toward(c, delta)

	match c.state:
		State.ENTER:
			if c.timer >= _DURATION[State.ENTER] or _arrived(c):
				_set_state(c, State.BROWSE)
		State.BROWSE:
			if c.timer >= _DURATION[State.BROWSE]:
				# Some browsers leave without buying. A shop where every
				# visitor converts reads as a spreadsheet, not a shop.
				if randf() < 0.22:
					c.target = _exit_spot()
					_set_state(c, State.LEAVE)
				else:
					c.target = _counter_spot()
					_set_state(c, State.QUEUE)
					_queue.append(c)
		State.QUEUE:
			pass  # released by _serve()
		State.PAY:
			if c.timer >= _DURATION[State.PAY]:
				c.target = _exit_spot()
				_set_state(c, State.LEAVE)
		State.LEAVE:
			if c.timer >= _DURATION[State.LEAVE] or _arrived(c):
				_retire(c)


func _set_state(c: Customer, s: int) -> void:
	c.state = s
	c.timer = 0.0
	var clip: String = _CLIP[s]
	if c.view.has_clip(clip):
		c.view.play(clip)


func _move_toward(c: Customer, delta: float) -> void:
	var to := c.target - c.view.position
	to.y = 0.0
	var dist := to.length()
	if dist < 0.06:
		return
	var step := minf(WALK_SPEED * delta, dist)
	c.view.position += to.normalized() * step
	# Face the direction of travel. Godot's -Z is forward, hence the offset.
	c.view.rotation.y = atan2(to.x, to.z) + PI


func _arrived(c: Customer) -> bool:
	var to := c.target - c.view.position
	to.y = 0.0
	return to.length() < 0.12


func _retire(c: Customer) -> void:
	c.active = false
	c.view.visible = false
	_queue.erase(c)


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------

func _serve(delta: float) -> void:
	if _queue.is_empty():
		return
	var front: Customer = _queue[0]
	if front.state != State.QUEUE or not _arrived(front):
		return

	# Throughput scales with staff and the speed upgrade.
	_serve_progress += delta * Economy.service_rate() * maxi(1, Economy.staff_count())
	if _serve_progress < 1.0:
		return
	_serve_progress -= 1.0

	_queue.pop_front()
	var price := Economy.sell_pet(front.pet)
	customer_paid.emit(price)
	_set_state(front, State.PAY)
	Audio.ui("coin")
	Audio.pet(front.pet["species"])


func active_customers() -> int:
	return _active_count()


func queue_length() -> int:
	return _queue.size()
