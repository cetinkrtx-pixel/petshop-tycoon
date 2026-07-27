extends Node

## Autoload. Applies the mobile render and quality settings that cannot be
## expressed in project.godot because they depend on the device.
##
## Registered in project.godot as `GameConfig`.

## Devices below this pixel count get the cheaper settings. Chosen because
## 1080x1920 is the authoring resolution: anything at or under that is a phone
## doing real work, anything above is a tablet with headroom.
const LOW_END_PIXELS := 1080 * 1920

var quality: StringName = &"high"


func _ready() -> void:
	_apply_quality()
	# Idle games run for long sessions in a pocket. Capping the frame rate is
	# worth far more in battery and thermal headroom than the visual
	# difference between 30 and 60 fps on a mostly static shop scene.
	Engine.max_fps = 60
	get_tree().auto_accept_quit = true


func _apply_quality() -> void:
	var size := DisplayServer.window_get_size()
	var pixels := size.x * size.y
	var low := pixels <= LOW_END_PIXELS and OS.has_feature("mobile")
	quality = &"low" if low else &"high"

	if low:
		# Render at 80% and upscale. On a phone-sized panel this is close to
		# invisible and buys back a large fraction of the fragment cost.
		get_viewport().scaling_3d_scale = 0.8
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		RenderingServer.directional_shadow_atlas_set_size(1024, true)
	else:
		get_viewport().scaling_3d_scale = 1.0
		get_viewport().msaa_3d = Viewport.MSAA_2X


func is_low_end() -> bool:
	return quality == &"low"
