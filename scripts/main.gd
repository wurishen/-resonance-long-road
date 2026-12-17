extends Node3D

const PLAYER_SCRIPT = preload("res://scripts/player.gd")

var player: CharacterBody3D
var camera_pivot: Node3D
var anomaly_active := false
var status_label: Label
var prompt_label: Label
var anomaly_objects: Array[MeshInstance3D] = []
var clue_records: Array[Dictionary] = []
var clue_markers: Array[MeshInstance3D] = []
var found_clues: Dictionary = {}
var clue_count_label: Label
var ui_layer: CanvasLayer

func _ready() -> void:
    _build_world()
    _build_player()
    _build_ui()
    _set_status("第一章 · 失真少年  |  校园探索原型")
    _set_prompt("靠近发光残响，按 E 或点击「调查」")

func _build_world() -> void:
    var world_env := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_SKY
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.56, 0.63, 0.78)
    env.ambient_light_energy = 0.65
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    world_env.environment = env
    add_child(world_env)

    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48, -28, 0)
    sun.light_energy = 1.15
    sun.shadow_enabled = true
    add_child(sun)

    _box("校园地面", Vector3(0, -0.25, 0), Vector3(70, 0.5, 70), Color(0.34, 0.42, 0.34))
    _box("教学楼主体", Vector3(0, 4, -20), Vector3(30, 8, 8), Color(0.78, 0.72, 0.61))
    _box("教学楼屋顶", Vector3(0, 8.2, -20), Vector3(31, 0.5, 9), Color(0.38, 0.31, 0.29))
    _box("教学楼入口台阶", Vector3(0, 0.15, -14.5), Vector3(9, 0.3, 2), Color(0.58, 0.56, 0.52))
    _box("左侧走廊", Vector3(-13, 2.2, -8), Vector3(5, 4.4, 18), Color(0.72, 0.68, 0.58))
    _box("右侧走廊", Vector3(13, 2.2, -8), Vector3(5, 4.4, 18), Color(0.72, 0.68, 0.58))
    _box("操场围墙左", Vector3(-32, 1.3, 0), Vector3(1, 2.6, 64), Color(0.66, 0.64, 0.58))
    _box("操场围墙右", Vector3(32, 1.3, 0), Vector3(1, 2.6, 64), Color(0.66, 0.64, 0.58))
    _box("校门外道路", Vector3(0, -0.12, 34), Vector3(70, 0.25, 8), Color(0.19, 0.21, 0.23))

    for row in range(2):
        for col in range(7):
            var x := -12.0 + float(col) * 4.0
            var y := 3.0 + float(row) * 3.0
            _box("教学楼窗户", Vector3(x, y, -15.88), Vector3(2.0, 1.45, 0.12), Color(0.25, 0.43, 0.56))

    _box("校门左柱", Vector3(-8, 2.3, 29), Vector3(1.2, 4.6, 1.2), Color(0.72, 0.69, 0.61))
    _box("校门右柱", Vector3(8, 2.3, 29), Vector3(1.2, 4.6, 1.2), Color(0.72, 0.69, 0.61))
    _box("校门横梁", Vector3(0, 4.4, 29), Vector3(17, 0.8, 1.2), Color(0.56, 0.25, 0.22))

    _make_tree(Vector3(-22, 0, -4))
    _make_tree(Vector3(22, 0, -2))
    _make_tree(Vector3(-23, 0, 15))
    _make_tree(Vector3(23, 0, 16))
    _make_tree(Vector3(-15, 0, 22))
    _make_tree(Vector3(16, 0, 23))

    var remnant := _make_sphere("异常残响核心", Vector3(3.2, 1.25, -3.5), 0.72, Color(0.34, 0.82, 1.0))
    remnant.material_override.emission_enabled = true
    remnant.material_override.emission = Color(0.15, 0.65, 1.0)
    remnant.material_override.emission_energy_multiplier = 2.2
    anomaly_objects.append(remnant)

    for i in range(5):
        var shard := _make_box_mesh("空间碎片", Vector3(3.2 + sin(i * 1.25) * 1.5, 1.2 + i * 0.55, -3.5 + cos(i * 1.25) * 1.2),
            Vector3(0.18, 1.15, 0.18), Color(0.38, 0.86, 1.0))
        shard.rotation_degrees = Vector3(15 + i * 12, i * 31, 24 + i * 17)
        shard.visible = false
        anomaly_objects.append(shard)

    _build_clues()

func _build_clues() -> void:
    # Three separate observations form the first investigation chain.
    var entries := [
        {"id": "bell", "title": "错位的放学铃", "detail": "铃声从教学楼另一侧传来，但那里没有广播喇叭。", "position": Vector3(-8.0, 1.0, 1.0)},
        {"id": "desk", "title": "课桌上的旧划痕", "detail": "几道划痕与周围桌椅的摆放方向不一致，像是另一段空间留下的重影。", "position": Vector3(10.0, 1.0, -7.0)},
        {"id": "shadow", "title": "窗边的人影残帧", "detail": "窗玻璃里短暂映出一个人影，转头时却只剩空荡荡的走廊。", "position": Vector3(2.0, 1.0, -16.0)}
    ]
    for entry in entries:
        clue_records.append(entry)
        var marker := _make_sphere("调查线索_" + str(entry["id"]), entry["position"], 0.34, Color(0.45, 0.88, 1.0))
        marker.material_override.emission_enabled = true
        marker.material_override.emission = Color(0.2, 0.72, 1.0)
        marker.material_override.emission_energy_multiplier = 1.8
        clue_markers.append(marker)
func _build_player() -> void:
    player = CharacterBody3D.new()
    player.name = "林砚"
    player.position = Vector3(0, 0.1, 12)
    player.set_script(PLAYER_SCRIPT)

    # A CharacterBody3D needs a collision shape; without this the player falls through the floor.
    var player_collision := CollisionShape3D.new()
    var player_capsule := CapsuleShape3D.new()
    player_capsule.radius = 0.42
    player_capsule.height = 1.8
    player_collision.shape = player_capsule
    player_collision.position.y = 0.9
    player.add_child(player_collision)

    # Temporary articulated visual blockout; collision remains independent of the render model.
    var character_visual := Node3D.new()
    character_visual.name = "LinYanVisualBlockout"
    character_visual.set_script(preload("res://scripts/characters/linyan_visual_blockout.gd"))
    player.add_child(character_visual)

    var camera_pivot := Node3D.new()
    camera_pivot.name = "CameraPivot"
    camera_pivot.position.y = 1.45
    self.camera_pivot = camera_pivot
    player.add_child(camera_pivot)
    var spring := SpringArm3D.new()
    spring.spring_length = 6.0
    spring.margin = 0.2
    camera_pivot.add_child(spring)
    var camera := Camera3D.new()
    camera.current = true
    camera.fov = 68
    camera.position = Vector3(0, 0, 0)
    spring.add_child(camera)
    camera_pivot.rotation_degrees.x = -12
    add_child(player)

func _build_ui() -> void:
    ui_layer = CanvasLayer.new()
    add_child(ui_layer)
    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    ui_layer.add_child(root)

    status_label = Label.new()
    status_label.position = Vector2(28, 28)
    status_label.add_theme_font_size_override("font_size", 27)
    status_label.add_theme_color_override("font_color", Color(1, 1, 1))
    root.add_child(status_label)

    prompt_label = Label.new()
    prompt_label.position = Vector2(28, 90)
    prompt_label.add_theme_font_size_override("font_size", 21)
    prompt_label.add_theme_color_override("font_color", Color(0.78, 0.91, 1.0))
    root.add_child(prompt_label)

    clue_count_label = Label.new()
    clue_count_label.position = Vector2(28, 132)
    clue_count_label.text = "残响记录：0 / 3"
    clue_count_label.add_theme_font_size_override("font_size", 20)
    clue_count_label.add_theme_color_override("font_color", Color(0.72, 0.9, 1.0))
    root.add_child(clue_count_label)

    _add_hold_button(root, "↑", Vector2(112, -230), "move_forward")
    _add_hold_button(root, "↓", Vector2(112, -92), "move_back")
    _add_hold_button(root, "←", Vector2(34, -160), "move_left")
    _add_hold_button(root, "→", Vector2(190, -160), "move_right")

    # Upper-right touch area rotates the third-person camera without covering action buttons.
    var camera_area := Control.new()
    camera_area.name = "CameraDragArea"
    camera_area.anchor_left = 0.46
    camera_area.anchor_right = 1.0
    camera_area.anchor_top = 0.0
    camera_area.anchor_bottom = 0.70
    camera_area.mouse_filter = Control.MOUSE_FILTER_STOP
    camera_area.gui_input.connect(_on_camera_area_input)
    root.add_child(camera_area)

    var investigate := Button.new()
    investigate.text = "调查"
    investigate.size = Vector2(150, 76)
    investigate.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
    investigate.position = Vector2(-190, -145)
    investigate.add_theme_font_size_override("font_size", 25)
    investigate.pressed.connect(_try_interact)
    root.add_child(investigate)

    var sense := Button.new()
    sense.text = "感知"
    sense.size = Vector2(150, 76)
    sense.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
    sense.position = Vector2(-190, -55)
    sense.add_theme_font_size_override("font_size", 25)
    sense.pressed.connect(_toggle_anomaly)
    root.add_child(sense)

func _add_hold_button(parent: Control, caption: String, offset: Vector2, action: String) -> void:
    var button := Button.new()
    button.text = caption
    button.size = Vector2(76, 76)
    button.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
    button.position = offset
    button.add_theme_font_size_override("font_size", 28)
    button.button_down.connect(func(): Input.action_press(action))
    button.button_up.connect(func(): Input.action_release(action))
    parent.add_child(button)

func _on_camera_area_input(event: InputEvent) -> void:
    if camera_pivot == null:
        return
    if event is InputEventScreenDrag:
        camera_pivot.rotation.y -= event.relative.x * 0.005
        camera_pivot.rotation.x = clampf(camera_pivot.rotation.x - event.relative.y * 0.003, deg_to_rad(-35.0), deg_to_rad(12.0))
    elif event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
        camera_pivot.rotation.y -= event.relative.x * 0.005
        camera_pivot.rotation.x = clampf(camera_pivot.rotation.x - event.relative.y * 0.003, deg_to_rad(-35.0), deg_to_rad(12.0))

func _process(delta: float) -> void:
    var t := Time.get_ticks_msec() / 1000.0
    for i in range(anomaly_objects.size()):
        var item := anomaly_objects[i]
        if item == null:
            continue
        if i == 0:
            item.position.y = 1.25 + sin(t * 1.7) * 0.16
            item.rotate_y(delta * 0.55)
        elif anomaly_active:
            item.visible = true
            item.rotate_y(delta * (0.8 + i * 0.1))
        else:
            item.visible = false

    for i in range(clue_markers.size()):
        var marker := clue_markers[i]
        if marker == null:
            continue
        marker.visible = anomaly_active and not found_clues.has(str(clue_records[i]["id"]))
        if marker.visible:
            marker.position.y = float(clue_records[i]["position"].y) + sin(t * 1.6 + i) * 0.12
            marker.rotate_y(delta * 0.7)

    if Input.is_action_just_pressed("interact"):
        _try_interact()

func _toggle_anomaly() -> void:
    anomaly_active = not anomaly_active
    _set_status("意识感知：开启" if anomaly_active else "意识感知：关闭")
    if anomaly_active:
        _set_prompt("残响显现了。靠近蓝色核心并调查。")
    else:
        _set_prompt("普通视野已恢复。")

func _try_interact() -> void:
    if player == null:
        return
    var nearest_index := -1
    var nearest_distance := 999999.0
    for i in range(clue_records.size()):
        var clue_id := str(clue_records[i]["id"])
        if found_clues.has(clue_id):
            continue
        var clue_position: Vector3 = clue_records[i]["position"]
        var distance := Vector2(player.global_position.x, player.global_position.z).distance_to(Vector2(clue_position.x, clue_position.z))
        if distance < nearest_distance:
            nearest_distance = distance
            nearest_index = i

    if nearest_index < 0:
        _set_prompt("这附近暂时没有新的线索。")
        return
    if nearest_distance > 5.0:
        _set_prompt("靠近蓝色残响标记后再调查。")
        return
    if not anomaly_active:
        _set_prompt("你只能隐约察觉到异样。先开启「感知」再观察。")
        return

    var clue: Dictionary = clue_records[nearest_index]
    var clue_id := str(clue["id"])
    found_clues[clue_id] = true
    var total: int = found_clues.size()
    clue_count_label.text = "残响记录：%d / %d" % [total, clue_records.size()]
    _set_status("调查记录 %02d · %s" % [total, str(clue["title"])])
    _set_prompt(str(clue["detail"]))

    if total == clue_records.size():
        _set_status("阶段完成 · 三段残响已相互印证")
        _set_prompt("三段片段指向同一处旧日异常。林砚仍无法触碰它，只能把看到的一切记下来。远处的窗边，似乎有一道白色身影一闪而过……")

func _set_status(value: String) -> void:
    if status_label:
        status_label.text = value

func _set_prompt(value: String) -> void:
    if prompt_label:
        prompt_label.text = value

func _box(label: String, pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
    var node := MeshInstance3D.new()
    node.name = label
    var mesh := BoxMesh.new()
    mesh.size = size
    node.mesh = mesh
    node.position = pos
    var mat := StandardMaterial3D.new()
    mat.albedo_color = color
    mat.roughness = 0.9
    node.material_override = mat
    add_child(node)
    var body := StaticBody3D.new()
    body.position = pos
    var shape := CollisionShape3D.new()
    var box_shape := BoxShape3D.new()
    box_shape.size = size
    shape.shape = box_shape
    body.add_child(shape)
    add_child(body)
    return node

func _make_tree(pos: Vector3) -> void:
    var trunk := _make_box_mesh("树干", pos + Vector3(0, 1.2, 0), Vector3(0.45, 2.4, 0.45), Color(0.31, 0.22, 0.16))
    var crown := _make_sphere("树冠", pos + Vector3(0, 3.2, 0), 1.65, Color(0.20, 0.39, 0.27))
    trunk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
    crown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func _make_sphere(label: String, pos: Vector3, radius: float, color: Color) -> MeshInstance3D:
    var node := MeshInstance3D.new()
    node.name = label
    var mesh := SphereMesh.new()
    mesh.radius = radius
    mesh.height = radius * 2.0
    node.mesh = mesh
    node.position = pos
    var mat := StandardMaterial3D.new()
    mat.albedo_color = color
    mat.metallic = 0.08
    mat.roughness = 0.25
    mat.emission_enabled = true
    mat.emission = color * 0.35
    node.material_override = mat
    add_child(node)
    return node

func _make_box_mesh(label: String, pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
    var node := MeshInstance3D.new()
    node.name = label
    var mesh := BoxMesh.new()
    mesh.size = size
    node.mesh = mesh
    node.position = pos
    var mat := StandardMaterial3D.new()
    mat.albedo_color = color
    mat.emission_enabled = true
    mat.emission = color * 0.3
    node.material_override = mat
    add_child(node)
    return node
