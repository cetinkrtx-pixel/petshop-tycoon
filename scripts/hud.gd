extends CanvasLayer

## The heads-up display: wallet, upgrades, tier progress, store.
##
## Built in code rather than as a .tscn. Four upgrade buttons that differ only
## by icon, label and callback are four near-identical subtrees to keep in sync
## by hand, and the store list is generated from `IAP.PRODUCTS` anyway — a
## scene file would have to be regenerated every time a SKU changed.
##
## Every texture here comes from `tools/gen_assets.py`. Buttons are nine-patch
## with the margin recorded in `assets/ui/ui_metrics.json`, so one 512x208
## source stretches to any width without distorting its rounded corners.
##
## Layout is anchored, not positioned. Phones range from 16:9 to 20:9 and the
## safe area moves with the notch; absolute coordinates break on the second
## device you test.

const BTN_DIR := "res://assets/ui/buttons/"
const PANEL_DIR := "res://assets/ui/panels/"
const ICON_DIR := "res://assets/icons/"
## Nine-patch margins are in *source* pixels and map 1:1 to screen pixels, so
## the top and bottom together must fit inside the control's height. The button
## art is 512x208 and `ui_metrics.json` records a 72 px margin for it — but a
## button drawn 132 px tall cannot carry 144 px of vertical margin, and the
## corners smear when it tries. 52 leaves room and still keeps the rounded
## corner intact.
const NINE_MARGIN := 52
const BUTTON_H := 132

const UPGRADES := [
	{"kind": "speed", "icon": "upgrade/speed_96.png", "label": "Hız"},
	{"kind": "income", "icon": "upgrade/income_96.png", "label": "Gelir"},
	{"kind": "staff", "icon": "upgrade/staff_96.png", "label": "Personel"},
	{"kind": "capacity", "icon": "upgrade/capacity_96.png", "label": "Kapasite"},
]

var _coin_label: Label
var _gem_label: Label
var _tier_label: Label
var _tier_bar: ProgressBar
var _tier_button: Button
var _upgrade_buttons := {}
var _store: Control
var _toast_root: VBoxContainer


func _ready() -> void:
	layer = 10
	_build()
	Economy.coins_changed.connect(func(_v): _refresh())
	Economy.gems_changed.connect(func(_v): _refresh())
	Economy.tier_changed.connect(func(_i): _refresh())
	Economy.pet_sold.connect(_on_pet_sold)
	IAP.purchase_completed.connect(func(sku): _toast("Satın alındı: %s"
		% IAP.product(sku).get("title", sku)))
	IAP.purchase_failed.connect(func(_sku, reason): _toast("Başarısız: %s" % reason))
	_refresh()


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------

func _tex(path: String) -> Texture2D:
	if not ResourceLoader.exists(path):
		push_warning("HUD: missing '%s' — run tools/gen_assets.py" % path)
		return null
	return load(path) as Texture2D


func _nine(variant: String, state := "normal") -> NinePatchRect:
	var n := NinePatchRect.new()
	n.texture = _tex(BTN_DIR + "btn_%s_%s.png" % [variant, state])
	n.patch_margin_left = NINE_MARGIN
	n.patch_margin_right = NINE_MARGIN
	n.patch_margin_top = NINE_MARGIN
	n.patch_margin_bottom = NINE_MARGIN
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	n.set_anchors_preset(Control.PRESET_FULL_RECT)
	return n


## A button skinned with the generated art. Godot's StyleBoxTexture would be
## the idiomatic route, but the pressed state here is a *different image* with
## the face physically lower, not a tint — so the frames are swapped directly.
func _make_button(text: String, variant: String, on_press: Callable,
		icon_path := "") -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, BUTTON_H)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.flat = true
	b.clip_contents = false
	b.focus_mode = Control.FOCUS_NONE

	var normal := _nine(variant, "normal")
	var pressed := _nine(variant, "pressed")
	pressed.visible = false
	b.add_child(normal)
	b.add_child(pressed)
	b.move_child(normal, 0)
	b.move_child(pressed, 1)

	b.button_down.connect(func():
		normal.visible = false
		pressed.visible = true)
	b.button_up.connect(func():
		normal.visible = true
		pressed.visible = false)
	b.pressed.connect(on_press)

	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)

	if icon_path != "":
		var ic := TextureRect.new()
		ic.texture = _tex(ICON_DIR + icon_path)
		ic.custom_minimum_size = Vector2(52, 52)
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(ic)

	var lbl := Label.new()
	lbl.text = text
	lbl.add_theme_font_size_override("font_size", 30)
	lbl.add_theme_color_override("font_color", Palette.TEXT_ON_BRAND)
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(lbl)
	b.set_meta("label", lbl)
	return b


func _currency_chip(icon: String, initial: String) -> Array:
	var box := HBoxContainer.new()
	box.add_theme_constant_override("separation", 8)

	var ic := TextureRect.new()
	ic.texture = _tex(ICON_DIR + icon)
	ic.custom_minimum_size = Vector2(56, 56)
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	box.add_child(ic)

	var lbl := Label.new()
	lbl.text = initial
	lbl.add_theme_font_size_override("font_size", 36)
	lbl.add_theme_color_override("font_color", Palette.TEXT_PRIMARY)
	lbl.add_theme_color_override("font_outline_color", Palette.CREAM)
	lbl.add_theme_constant_override("outline_size", 6)
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	box.add_child(lbl)
	return [box, lbl]


func _build() -> void:
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	# -- top bar ------------------------------------------------------------
	var top := MarginContainer.new()
	top.set_anchors_preset(Control.PRESET_TOP_WIDE)
	top.add_theme_constant_override("margin_left", 24)
	top.add_theme_constant_override("margin_right", 24)
	top.add_theme_constant_override("margin_top", 28)
	root.add_child(top)

	var top_row := HBoxContainer.new()
	top_row.add_theme_constant_override("separation", 28)
	top.add_child(top_row)

	var coin := _currency_chip("currency/coin_96.png", "0")
	top_row.add_child(coin[0])
	_coin_label = coin[1]

	var gem := _currency_chip("currency/gem_96.png", "0")
	top_row.add_child(gem[0])
	_gem_label = gem[1]

	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_row.add_child(spacer)

	var sound := _make_button("", "neutral",
		func():
			var on := Audio.toggle_mute("Master")
			Audio.ui("tap")
			_toast("Ses %s" % ("açık" if on else "kapalı")),
		"system/sound_on_96.png")
	sound.custom_minimum_size = Vector2(132, BUTTON_H)
	sound.size_flags_horizontal = Control.SIZE_SHRINK_END
	top_row.add_child(sound)

	# -- tier progress ------------------------------------------------------
	var tier_box := VBoxContainer.new()
	tier_box.set_anchors_preset(Control.PRESET_TOP_WIDE)
	tier_box.offset_top = 116
	tier_box.offset_left = 24
	tier_box.offset_right = -24
	tier_box.add_theme_constant_override("separation", 6)
	root.add_child(tier_box)

	_tier_label = Label.new()
	_tier_label.add_theme_font_size_override("font_size", 26)
	_tier_label.add_theme_color_override("font_color", Palette.TEXT_SECONDARY)
	_tier_label.add_theme_color_override("font_outline_color", Palette.CREAM)
	_tier_label.add_theme_constant_override("outline_size", 5)
	tier_box.add_child(_tier_label)

	_tier_bar = ProgressBar.new()
	_tier_bar.custom_minimum_size = Vector2(0, 18)
	_tier_bar.show_percentage = false
	_tier_bar.max_value = 1.0
	tier_box.add_child(_tier_bar)

	# -- bottom controls ----------------------------------------------------
	var bottom := VBoxContainer.new()
	bottom.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	bottom.offset_left = 20
	bottom.offset_right = -20
	# Tier button + two grid rows + store button + three separations. Sized
	# from the parts rather than guessed: the first pass reserved 286 px for
	# 576 px of content and the bottom two upgrade buttons fell off screen.
	const SEP := 12
	bottom.offset_top = -(BUTTON_H * 4 + SEP * 4 + 28)
	bottom.offset_bottom = -28
	bottom.add_theme_constant_override("separation", SEP)
	root.add_child(bottom)

	_tier_button = _make_button("Mağazayı Büyüt", "premium",
		func():
			if Economy.upgrade_tier():
				Audio.ui("level_up")
				_toast("Yeni mağaza açıldı!")
			else:
				Audio.ui("error")
				_toast("Yeterli altın yok"),
		"shop/shop_96.png")
	bottom.add_child(_tier_button)

	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	bottom.add_child(grid)

	for u in UPGRADES:
		var kind: String = u["kind"]
		var b := _make_button(u["label"], "primary",
			func():
				if Economy.buy_upgrade(kind):
					Audio.ui("confirm")
				else:
					Audio.ui("error")
					_toast("Yeterli altın yok"),
			u["icon"])
		grid.add_child(b)
		_upgrade_buttons[kind] = b

	var store_btn := _make_button("Mağaza", "secondary",
		func():
			Audio.ui("tap")
			_store.visible = not _store.visible,
		"currency/gem_96.png")
	bottom.add_child(store_btn)

	_build_store(root)

	_toast_root = VBoxContainer.new()
	_toast_root.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_toast_root.offset_top = 220
	_toast_root.alignment = BoxContainer.ALIGNMENT_CENTER
	_toast_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_toast_root)


func _build_store(root: Control) -> void:
	_store = Control.new()
	_store.set_anchors_preset(Control.PRESET_FULL_RECT)
	_store.visible = false
	root.add_child(_store)

	var dim := ColorRect.new()
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(Palette.INK_DEEP, 0.62)
	_store.add_child(dim)

	var panel := NinePatchRect.new()
	panel.texture = _tex(PANEL_DIR + "panel_card.png")
	panel.patch_margin_left = 96
	panel.patch_margin_right = 96
	panel.patch_margin_top = 96
	panel.patch_margin_bottom = 96
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.offset_left = 40
	panel.offset_right = -40
	panel.offset_top = 180
	panel.offset_bottom = -180
	_store.add_child(panel)

	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 44)
	panel.add_child(margin)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	margin.add_child(col)

	var title := Label.new()
	title.text = "Mağaza"
	title.add_theme_font_size_override("font_size", 44)
	title.add_theme_color_override("font_color", Palette.TEXT_PRIMARY)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(title)

	if not IAP.available:
		var note := Label.new()
		note.text = "Faturalandırma bağlı değil — docs/MOBILE_BUILD.md"
		note.add_theme_font_size_override("font_size", 20)
		note.add_theme_color_override("font_color", Palette.TEXT_MUTED)
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		col.add_child(note)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(scroll)

	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 10)
	scroll.add_child(list)

	for sku in IAP.PRODUCTS:
		var p: Dictionary = IAP.PRODUCTS[sku]
		var variant := "premium" if p["kind"] == IAP.Kind.ENTITLEMENT else "info"
		var b := _make_button(p["title"], variant,
			func(): IAP.purchase(sku))
		list.add_child(b)

	var close := _make_button("Kapat", "neutral",
		func():
			Audio.ui("cancel")
			_store.visible = false)
	col.add_child(close)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

func _refresh() -> void:
	_coin_label.text = Economy.fmt(Economy.coins)
	_gem_label.text = str(Economy.gems)

	var tier: Dictionary = Catalog.tier(Economy.tier_index)
	_tier_label.text = tier["name"]

	var cost := Economy.next_tier_cost()
	if cost > 0.0:
		_tier_bar.value = clampf(Economy.coins / cost, 0.0, 1.0)
		_set_button_text(_tier_button, "Büyüt  %s" % Economy.fmt(cost))
		_tier_button.disabled = not Economy.can_upgrade_tier()
		_tier_button.modulate = Color.WHITE if not _tier_button.disabled \
			else Color(1, 1, 1, 0.55)
	else:
		_tier_bar.value = 1.0
		_set_button_text(_tier_button, "En üst seviye")
		_tier_button.disabled = true
		_tier_button.modulate = Color(1, 1, 1, 0.55)

	for kind in _upgrade_buttons:
		var b: Button = _upgrade_buttons[kind]
		var lvl: int = Economy.upgrades.get(kind, 0)
		_set_button_text(b, "%s  %s" % [lvl, Economy.fmt(Economy.upgrade_cost(kind))])
		var ok := Economy.can_afford_upgrade(kind)
		b.disabled = not ok
		b.modulate = Color.WHITE if ok else Color(1, 1, 1, 0.55)


func _set_button_text(b: Button, text: String) -> void:
	var lbl := b.get_meta("label") as Label
	if lbl != null:
		lbl.text = text


func _on_pet_sold(_pet_id: String, price: float) -> void:
	_toast("+%s" % Economy.fmt(price), Palette.SUCCESS, 0.9)


## Floating text. Rises and fades, then frees itself — the standard idle-game
## feedback that a number changed, which a silently updating counter does not
## give.
func _toast(text: String, color := Color.WHITE, life := 1.6) -> void:
	if _toast_root == null:
		return
	if color == Color.WHITE:
		color = Palette.TEXT_PRIMARY

	var lbl := Label.new()
	lbl.text = text
	lbl.add_theme_font_size_override("font_size", 34)
	lbl.add_theme_color_override("font_color", color)
	lbl.add_theme_color_override("font_outline_color", Palette.CREAM)
	lbl.add_theme_constant_override("outline_size", 6)
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast_root.add_child(lbl)

	# Cap the stack. A busy shop fires several sales a second and an unbounded
	# column of toasts covers the game.
	while _toast_root.get_child_count() > 5:
		_toast_root.get_child(0).queue_free()
		_toast_root.remove_child(_toast_root.get_child(0))

	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(lbl, "position:y", lbl.position.y - 60.0, life)
	tw.tween_property(lbl, "modulate:a", 0.0, life).set_ease(Tween.EASE_IN)
	tw.chain().tween_callback(lbl.queue_free)
