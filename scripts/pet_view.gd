class_name PetView
extends Node3D

## Loads a pet GLB and drives its clips through an AnimationTree state machine.
##
## The state machine is built in code from whatever clips the GLB actually
## contains rather than authored as a .tres per pet. There are twenty pets and
## they share one clip vocabulary, so twenty hand-built state machines would be
## twenty copies of the same graph waiting to drift apart — and a pet whose
## export silently lost a clip would fail at runtime instead of at load.
##
## LOD is switched by distance here rather than with a VisibleOnScreenNotifier
## because the shop camera orbits a fixed scene: distance is known, cheap, and
## does not need a signal round-trip per pet per frame.

signal clip_finished(clip: String)

const CLIP_IDLE := "idle"

## Clips that loop forever once entered. Everything else plays once and falls
## back to idle — the distinction has to live somewhere, and the alternative
## (a loop flag in the GLB) is not something glTF carries.
const LOOPING := ["idle", "walk", "run", "swim"]

@export var pet_id: String = "":
	set(value):
		pet_id = value
		if is_inside_tree():
			_reload()

@export var auto_lod: bool = true
@export var lod_distances: PackedFloat32Array = [6.0, 14.0]

## Uniform scale applied to the loaded model.
##
## The meshes are built at real-world size — a cat is 30 cm tall — and that is
## correct for the source assets. It is wrong on screen: in a 7 m room shot
## from 7 m away, a real cat is about fifteen pixels and a goldfish is
## invisible. Tycoon games scale display animals up so the thing the player is
## buying is actually legible. Kept as a view property rather than baked into
## the GLB so the models stay physically sized for anything else that uses them.
@export var display_scale: float = 1.0:
	set(v):
		display_scale = maxf(0.01, v)
		if _model != null:
			_apply_scale()

var _model: Node3D
var _anim_player: AnimationPlayer
var _tree: AnimationTree
var _state: AnimationNodeStateMachinePlayback
var _clips: PackedStringArray = []
var _lod_nodes: Array[Node3D] = []
var _current_lod := -1


func _ready() -> void:
	if pet_id != "":
		_reload()


func _reload() -> void:
	for c in get_children():
		c.queue_free()
	_lod_nodes.clear()
	_current_lod = -1

	# Pets and characters are the same problem: a GLB with a skeleton and a
	# handful of named clips. Rather than duplicate this whole node for humans,
	# the id is looked up in both tables.
	var data := Catalog.pet(pet_id)
	if data.is_empty():
		data = Catalog.character(pet_id)
	if data.is_empty():
		push_warning("PetView: unknown id '%s' (not a pet or character)" % pet_id)
		return

	_model = _instantiate(data["mesh"])
	if _model == null:
		return
	add_child(_model)
	_lod_nodes.append(_model)

	if auto_lod:
		for i in range(1, Catalog.LOD_RATIOS.size()):
			var path: String = String(data["mesh"]).replace(".glb", "_LOD%d.glb" % i)
			var lod := _instantiate(path)
			if lod != null:
				lod.visible = false
				add_child(lod)
				_lod_nodes.append(lod)

	_apply_scale()
	_setup_animation()
	_set_lod(0)


func _apply_scale() -> void:
	for n in _lod_nodes:
		n.scale = Vector3.ONE * display_scale


## True while the state machine is actually advancing. Used by the shop audit:
## a model can be present, visible and completely static, and "it is in the
## scene" is not the claim that matters.
func current_state() -> String:
	if _state == null:
		return ""
	return String(_state.get_current_node())


func _instantiate(path: String) -> Node3D:
	if not ResourceLoader.exists(path):
		push_warning("PetView: missing mesh '%s' — run tools/gen_3d.py" % path)
		return null
	var packed := load(path) as PackedScene
	if packed == null:
		push_warning("PetView: '%s' is not a PackedScene" % path)
		return null
	return packed.instantiate() as Node3D


func _setup_animation() -> void:
	_anim_player = _find_animation_player(_model)
	if _anim_player == null:
		push_warning("PetView: '%s' has no AnimationPlayer" % pet_id)
		return

	# glTF prefixes imported clips; normalise so callers can ask for "walk".
	_clips.clear()
	for name in _anim_player.get_animation_list():
		_clips.append(name)
		var anim := _anim_player.get_animation(name)
		if anim != null:
			anim.loop_mode = (Animation.LOOP_LINEAR
				if _base_name(name) in LOOPING
				else Animation.LOOP_NONE)

	var sm := AnimationNodeStateMachine.new()
	var placed: Array[String] = []
	var i := 0
	for name in _clips:
		var node := AnimationNodeAnimation.new()
		node.animation = name
		sm.add_node(_base_name(name), node, Vector2(200 * (i % 4), 120 * (i / 4)))
		placed.append(_base_name(name))
		i += 1

	if placed.is_empty():
		return

	var home := CLIP_IDLE if CLIP_IDLE in placed else placed[0]
	# AnimationNodeStateMachine has no set_start_node(). Godot creates implicit
	# "Start" and "End" nodes, and the entry state is whichever node "Start"
	# transitions into.
	#
	# This one must be ADVANCE_MODE_AUTO. ENABLED only means "travel() is
	# allowed to take this edge" — it does not fire on its own, so with ENABLED
	# every model sat on the Start node forever, visible and completely
	# motionless, and nothing in the logs said so.
	sm.add_transition("Start", home, _transition(0.0, true))

	# Fully connected: any clip can interrupt any other. A pet reacting to a
	# tap mid-walk must not have to finish the walk cycle first. These stay
	# ENABLED — they are taken by travel(), not automatically.
	for a in placed:
		for b in placed:
			if a == b:
				continue
			sm.add_transition(a, b, _transition(0.18))

	_tree = AnimationTree.new()
	_tree.tree_root = sm
	# Must be in the tree before get_path_to(): a node outside the scene tree
	# shares no ancestor with the AnimationPlayer, so the path cannot resolve.
	add_child(_tree)
	_tree.anim_player = _tree.get_path_to(_anim_player)
	_tree.active = true
	_state = _tree.get("parameters/playback")

	# Kick the playback explicitly rather than relying on the Start node to
	# advance. Neither ADVANCE_MODE_ENABLED nor AUTO moved it off "Start" —
	# every model stood frozen in bind pose, present and visible and doing
	# nothing. start() is the documented way to name the initial state and it
	# is the only one that actually works here.
	if _state != null:
		_state.start(home)

	_anim_player.animation_finished.connect(_on_finished)


static func _transition(xfade: float,
		auto := false) -> AnimationNodeStateMachineTransition:
	var t := AnimationNodeStateMachineTransition.new()
	t.switch_mode = AnimationNodeStateMachineTransition.SWITCH_MODE_SYNC
	t.xfade_time = xfade
	t.advance_mode = (AnimationNodeStateMachineTransition.ADVANCE_MODE_AUTO
		if auto else AnimationNodeStateMachineTransition.ADVANCE_MODE_ENABLED)
	return t


func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for c in node.get_children():
		var found := _find_animation_player(c)
		if found != null:
			return found
	return null


static func _base_name(clip: String) -> String:
	## glTF import yields names like "Armature|walk" or "walk"; take the tail.
	var parts := clip.split("|")
	return parts[parts.size() - 1]


func _on_finished(clip: String) -> void:
	var base := _base_name(clip)
	clip_finished.emit(base)
	if base not in LOOPING:
		play(CLIP_IDLE)


## Play a clip by base name. Unknown names are ignored with a warning rather
## than crashing — a missing clip is an asset bug, not a reason to stop the game.
func play(clip: String) -> void:
	if _state == null:
		return
	if not has_clip(clip):
		push_warning("PetView '%s': no clip '%s' (have: %s)"
			% [pet_id, clip, ", ".join(clip_names())])
		return
	_state.travel(clip)


func has_clip(clip: String) -> bool:
	for c in _clips:
		if _base_name(c) == clip:
			return true
	return false


func clip_names() -> PackedStringArray:
	var out := PackedStringArray()
	for c in _clips:
		out.append(_base_name(c))
	return out


func _process(_delta: float) -> void:
	if auto_lod and _lod_nodes.size() > 1:
		var cam := get_viewport().get_camera_3d()
		if cam != null:
			_update_lod(global_position.distance_to(cam.global_position))


func _update_lod(distance: float) -> void:
	var want := _lod_nodes.size() - 1
	for i in lod_distances.size():
		if distance < lod_distances[i]:
			want = i
			break
	_set_lod(mini(want, _lod_nodes.size() - 1))


func _set_lod(index: int) -> void:
	if index == _current_lod:
		return
	_current_lod = index
	for i in _lod_nodes.size():
		_lod_nodes[i].visible = (i == index)
	# Only LOD0 carries the skeleton, so animation stops mattering past it.
	if _tree != null:
		_tree.active = (index == 0)
