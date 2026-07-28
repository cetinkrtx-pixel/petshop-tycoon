extends Node3D

## Assembles a complete shop: room, props, pets, staff.
##
## The layout lives in `Catalog.LAYOUTS` in normalised room coordinates, so one
## description covers all four tiers even though the rooms differ in size by a
## factor of two. Building the scene in code rather than authoring four .tscn
## files means a layout change is one edit to `catalog.py` instead of four
## scene files hand-nudged into agreement.
##
## Press 1-4 to switch tier, SPACE to cycle the animation clip everyone plays.

const ROTATE_SPEED := 0.22

## Must match CEIL_H in tools/blender/build_environment.py. The camera has to
## stay below it or it looks at the roof.
const CEIL_H := 3.2

## Per-species display scale. See PetView.display_scale for why the models are
## not simply built bigger.
const PET_DISPLAY_SCALE := {
	# Second pass. 2.4 made a cat taller than the shopkeeper and pushed it out
	# of frame; these read clearly without dominating the room.
	"cat": 1.5, "dog": 1.4, "rabbit": 1.3, "bird": 2.6, "fish": 2.6,
}

## Run the customer simulation. Off makes this a pure asset-review scene.
@export var simulate: bool = true

@export_range(0, 3) var tier_index: int = 0:
	set(value):
		tier_index = clampi(value, 0, Catalog.TIERS.size() - 1)
		# is_node_ready(), not is_inside_tree(): a node is in the tree slightly
		# before its @onready vars are assigned, and _rebuild() dereferences
		# every one of them.
		if is_node_ready():
			_rebuild()

@export var populate: bool = true
@export var orbit: bool = true

var _room: Node3D
var _sim: Simulation
var _built := false
var _views: Array[PetView] = []
var _clip_index := 0
var _angle := 0.0

@onready var _camera: Camera3D = $CameraRig/Camera3D
@onready var _rig: Node3D = $CameraRig
@onready var _content: Node3D = $Content
@onready var _key: DirectionalLight3D = $KeyLight


func _ready() -> void:
	# `godot --headless scenes/shop.tscn -- --tier=3` builds one tier and
	# reports what it found. That is the only way a CI run can prove all four
	# tiers still assemble; the keyboard shortcuts need a human at a window.
	Economy.tier_changed.connect(func(i): tier_index = i)

	var forced := -1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tier="):
			forced = a.trim_prefix("--tier=").to_int()
		elif a == "--no-sim":
			simulate = false
		elif a.begins_with("--screenshot="):
			_shot_path = a.trim_prefix("--screenshot=")
		elif a.begins_with("--shot-frame="):
			_shot_frame = a.trim_prefix("--shot-frame=").to_int()

	# The override has to move *Economy*, not just this scene. Setting the
	# scene's tier alone rebuilt the room but left prices, the pet pool and the
	# income multiplier at whatever the save said — a luxury hall selling
	# 700-coin starters.
	if forced >= 0:
		Economy.tier_index = forced
	else:
		tier_index = Economy.tier_index

	# `is_node_ready()` is already true *inside* `_ready()`, so both branches
	# above may have rebuilt via the setter. Without this guard the shop gets
	# built twice on every start and the first copy is thrown away.
	if not _built:
		_rebuild()


func _rebuild() -> void:
	_built = true
	for c in _content.get_children():
		c.queue_free()
	_views.clear()

	var tier: Dictionary = Catalog.tier(tier_index)
	var key: String = tier["key"]
	var size: Vector2 = Catalog.ROOM_SIZES.get(key, Vector2(7, 5))

	_room = _spawn("res://assets/environment/shop_%s.glb" % key, Vector3.ZERO)
	if _room != null:
		_content.add_child(_room)

	# Each tier gets its own light colour. The upgrade has to read as a
	# different place, and changing the colour of the air is most of that.
	_key.light_color = Color(tier["accent"])

	for p in Catalog.LAYOUTS.get(key, []):
		var node := _spawn("res://assets/props/%s.glb" % p["key"],
			_to_world(p["x"], p["z"], size))
		if node != null:
			node.rotation.y = deg_to_rad(p["rot"])
			_content.add_child(node)

	if populate:
		_place_pets(key, size)
		_place_staff(key, size)

	Audio.ambience(key)

	if simulate:
		_sim = Simulation.new()
		_sim.name = "Simulation"
		_content.add_child(_sim)
		_sim.configure(key, size)
		_sim.customer_paid.connect(_on_customer_paid)

	_frame_camera(size)
	print("Shop '%s': %.1fx%.1f m, %d props, %d animated, sim=%s, coins=%s"
		% [key, size.x, size.y, Catalog.LAYOUTS.get(key, []).size(),
		_views.size(), simulate, Economy.fmt(Economy.coins)])
	if OS.is_debug_build():
		_audit()


## Reports what actually ended up in the scene with a visible mesh.
##
## Counting the nodes we created is not the same as counting what renders — a
## PetView whose GLB failed to load, or whose LOD logic hid every child, still
## counts as "placed". This walks the tree and reports real MeshInstance3D
## visibility and world position, which is the only claim worth making.
func _audit() -> void:
	# Deferred. Called straight from _rebuild() it samples frame zero, before
	# the AnimationTree has ticked once, so every clip reads as "Start" whether
	# or not the state machine is working — which is exactly the bug it exists
	# to catch. Half a second in, the reading means something.
	await get_tree().create_timer(0.5).timeout
	if not is_inside_tree():
		return

	var report := {}
	for v in _views:
		var meshes := 0
		var visible_meshes := 0
		for m in _find_meshes(v):
			meshes += 1
			if m.is_visible_in_tree():
				visible_meshes += 1
		report[v.pet_id] = [meshes, visible_meshes, v.global_position, v]
	print("  audit: %d views" % _views.size())
	for id in report:
		var r = report[id]
		var view: PetView = r[3]
		# Height on screen matters more than presence. Reported so a future
		# scale regression shows up as a number, not as "looks empty".
		var aabb := _visual_height(view)
		print("    %-14s meshes=%d visible=%d h=%.2fm clip=%s pos=%.2f,%.2f,%.2f"
			% [id, r[0], r[1], aabb, view.current_state(),
			r[2].x, r[2].y, r[2].z])

	var prop_meshes := 0
	for c in _content.get_children():
		if c is PetView:
			continue
		prop_meshes += _find_meshes(c).size()
	print("    props/room meshes: %d" % prop_meshes)

	# Audio proves itself the same way the meshes do: by reporting that a
	# player is actually running, not that a file exists on disk.
	Audio.ui("coin")
	await get_tree().create_timer(0.1).timeout
	print("    audio: ambience=%s sfx=%d buses=%s"
		% [Audio.ambience_playing(), Audio.sfx_playing(),
		Audio.bus_summary()])


func _visual_height(n: Node) -> float:
	var hi := 0.0
	for m in _find_meshes(n):
		if m.mesh == null:
			continue
		var a: AABB = m.global_transform * m.mesh.get_aabb()
		hi = maxf(hi, a.position.y + a.size.y)
	return hi


func _find_meshes(n: Node) -> Array:
	var out: Array = []
	if n is MeshInstance3D:
		out.append(n)
	for c in n.get_children():
		out.append_array(_find_meshes(c))
	return out


func _on_customer_paid(price: float) -> void:
	# One pet in the room reacts to each sale, so the economy is visible in the
	# scene rather than only in a number.
	if not _views.is_empty():
		var v: PetView = _views[randi() % _views.size()]
		if v.has_clip("happy"):
			v.play("happy")
	print("sale +%s  (coins %s, served %d)"
		% [Economy.fmt(price), Economy.fmt(Economy.coins),
		Economy.customers_served])


## Normalised room coordinates -> world.
##
## The catalog says `z = +0.5` is the back wall, because that is how the room
## is modelled: build_environment.py puts it at +Y in Blender, where +Y is
## depth. glTF is exported with `export_yup`, which maps Blender +Y to glTF
## **-Z** — so the back wall arrives in Godot at negative Z and the open,
## camera-facing side is at positive Z.
##
## Flipping the sign once here is the whole correction. Without it the camera
## sat outside the back wall photographing its exterior, and every prop meant
## for the back of the shop was placed at the front.
static func _to_world(nx: float, nz: float, size: Vector2) -> Vector3:
	return Vector3(nx * size.x, 0.0, -nz * size.y)


func _spawn(path: String, pos: Vector3) -> Node3D:
	if not ResourceLoader.exists(path):
		push_warning("Shop: missing '%s' — run tools/gen_3d.py" % path)
		return null
	var packed := load(path) as PackedScene
	if packed == null:
		return null
	var node := packed.instantiate() as Node3D
	node.position = pos
	return node


func _place_pets(key: String, size: Vector2) -> void:
	var spots: Array = Catalog.PET_SPOTS.get(key, [])
	if spots.is_empty():
		return
	# Pets this tier can stock, cycled so a small shop shows the cheap starters
	# and a luxury hall shows the exotics.
	var pool := Economy.available_pets()
	for i in spots.size():
		var data: Dictionary = pool[(i * 3 + tier_index) % pool.size()]
		var view := PetView.new()
		view.pet_id = data["id"]
		# Species-dependent, because the real sizes differ by an order of
		# magnitude: a goldfish scaled like a dog is still invisible. These
		# bring every display animal to roughly the same on-screen mass.
		view.display_scale = PET_DISPLAY_SCALE.get(data["species"], 2.0)
		view.position = _to_world(spots[i].x, spots[i].y, size)
		# No 180 flip. The pets are modelled facing -Y in Blender, which
		# `export_yup` maps to +Z — already toward the camera. Adding 180 on
		# top of that turned the whole display line to face the back wall.
		view.rotation.y = deg_to_rad((i % 3 - 1) * 24.0)
		_content.add_child(view)
		_views.append(view)


func _place_staff(key: String, size: Vector2) -> void:
	for st in Catalog.STATIONS.get(key, []):
		var role: String = st["role"]
		var matches := Catalog.CHARACTERS.filter(func(c): return c["role"] == role)
		if matches.is_empty():
			continue
		var view := PetView.new()
		view.pet_id = matches[0]["id"]
		view.position = _to_world(st["x"], st["z"], size)
		view.rotation.y = deg_to_rad(st["facing"])
		_content.add_child(view)
		_views.append(view)


func _frame_camera(size: Vector2) -> void:
	# Camera height must stay *under* the ceiling. The first version scaled
	# height with room span and put the camera at 3.6 m in a 3.2 m room — the
	# shot was the outside of the roof with a sliver of interior below it.
	# Height now barely moves; distance does the work.
	var span := maxf(size.x, size.y)
	var height := minf(2.2 + span * 0.05, CEIL_H - 0.5)
	var dist := size.y * 0.5 + span * 0.62 + 3.2

	_rig.position = Vector3.ZERO
	# +Z is the open side of the room — see _to_world().
	_camera.position = Vector3(0.0, height, dist)
	# Aim slightly into the room and low, so the floor and the pets on it fill
	# the frame instead of the back wall. In portrait a wide room is cropped
	# horizontally, which is the correct trade — the shop reads as deep.
	_camera.look_at(Vector3(0.0, 1.0, -size.y * 0.16), Vector3.UP)


func _process(delta: float) -> void:
	if orbit:
		_angle += delta * ROTATE_SPEED
		_rig.rotation.y = sin(_angle) * 0.34
	_capture_tick()


## `godot --path . scenes/shop.tscn -- --screenshot=out.png --shot-frame=180`
## renders the game to a PNG and exits. Headless cannot rasterise, so this is
## the only way to verify a HUD layout without a human looking at a window.
var _shot_path := ""
var _shot_frame := 180
var _frames := 0


func _capture_tick() -> void:
	if _shot_path == "":
		return
	_frames += 1
	if _frames < _shot_frame:
		return
	# Wait for the frame to finish drawing, or the texture is a frame behind
	# and the first capture comes out empty.
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(_shot_path)
	print("screenshot -> %s (%dx%d)" % [_shot_path, img.get_width(), img.get_height()])
	get_tree().quit()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: tier_index = 0
			KEY_2: tier_index = 1
			KEY_3: tier_index = 2
			KEY_4: tier_index = 3
			KEY_SPACE: _next_clip()
			KEY_O: orbit = not orbit
			KEY_U: _buy("speed")
			KEY_I: _buy("income")
			KEY_P: _buy("staff")
			KEY_T: _try_tier_up()
	elif event is InputEventScreenTouch and event.pressed:
		_next_clip()


func _buy(kind: String) -> void:
	if Economy.buy_upgrade(kind):
		Audio.ui("confirm")
		print("%s -> lvl %d  (coins %s)"
			% [kind, Economy.upgrades[kind], Economy.fmt(Economy.coins)])
	else:
		Audio.ui("error")
		print("%s costs %s, have %s"
			% [kind, Economy.fmt(Economy.upgrade_cost(kind)),
			Economy.fmt(Economy.coins)])


func _try_tier_up() -> void:
	if Economy.upgrade_tier():
		Audio.ui("level_up")
	else:
		Audio.ui("error")
		var c := Economy.next_tier_cost()
		print("tier up needs %s" % (Economy.fmt(c) if c > 0 else "—"))


func _next_clip() -> void:
	if _views.is_empty():
		return
	# Clip vocabularies differ between pets and staff, so ask each view what it
	# has and skip the ones that lack the chosen name rather than warning
	# twenty times per press.
	var names := _views[0].clip_names()
	if names.is_empty():
		return
	_clip_index = (_clip_index + 1) % names.size()
	var clip: String = names[_clip_index]
	for v in _views:
		if v.has_clip(clip):
			v.play(clip)
	print("clip -> ", clip)
