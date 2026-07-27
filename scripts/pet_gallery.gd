extends Node3D

## Asset review scene: lays every built pet out on a grid and cycles their
## clips. This is not gameplay — it is the thing you open after a
## `tools/gen_3d.py` run to see whether twenty pets still look like one family,
## which a folder of .glb files cannot tell you.
##
## Tap or press SPACE to advance the clip, arrow keys to page through species.

const SPACING := 0.85
const COLUMNS := 5

var _views: Array[PetView] = []
var _clip_index := 0
var _species_filter := ""

@onready var _root: Node3D = $Pets
@onready var _camera: Camera3D = $Camera3D


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	for v in _views:
		v.queue_free()
	_views.clear()

	var pets := Catalog.PETS
	if _species_filter != "":
		pets = Catalog.pets_of(_species_filter)

	if pets.is_empty():
		push_warning("No pets in catalog. Run: python tools/gen_assets.py")
		return

	var rows := ceili(float(pets.size()) / COLUMNS)
	for i in pets.size():
		var view := PetView.new()
		view.pet_id = pets[i]["id"]
		view.auto_lod = true
		var col := i % COLUMNS
		var row := i / COLUMNS
		view.position = Vector3(
			(col - (COLUMNS - 1) * 0.5) * SPACING,
			0.0,
			(row - (rows - 1) * 0.5) * SPACING)
		_root.add_child(view)
		_views.append(view)

	# Frame the grid so the whole roster is visible whatever its size.
	var span := maxf(COLUMNS, rows) * SPACING
	_camera.position = Vector3(0, span * 0.55 + 0.6, span * 1.05 + 0.8)
	_camera.look_at(Vector3(0, 0.2, 0), Vector3.UP)

	print("Gallery: %d pets" % _views.size())
	if not _views.is_empty():
		print("Clips: ", ", ".join(_views[0].clip_names()))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept") or \
			(event is InputEventScreenTouch and event.pressed):
		_next_clip()
	elif event.is_action_pressed("ui_right"):
		_cycle_species(1)
	elif event.is_action_pressed("ui_left"):
		_cycle_species(-1)


func _next_clip() -> void:
	if _views.is_empty():
		return
	var names := _views[0].clip_names()
	if names.is_empty():
		return
	_clip_index = (_clip_index + 1) % names.size()
	var clip := names[_clip_index]
	for v in _views:
		v.play(clip)
	print("clip -> ", clip)


func _cycle_species(dir: int) -> void:
	var options: Array = [""] + Catalog.SPECIES
	var idx := options.find(_species_filter)
	_species_filter = options[(idx + dir + options.size()) % options.size()]
	print("species -> ", _species_filter if _species_filter != "" else "all")
	_rebuild()
