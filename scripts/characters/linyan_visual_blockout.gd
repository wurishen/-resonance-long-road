extends Node3D
## 临时程序化人形：用于验证角色视觉比例与挂载流程。
## 这不是正式模型，也没有骨骼绑定或动画。

const SKIN := Color(0.91, 0.75, 0.65)
const HAIR := Color(0.12, 0.14, 0.19)
const JACKET := Color(0.22, 0.29, 0.40)
const SHIRT := Color(0.82, 0.83, 0.79)
const PANTS := Color(0.16, 0.19, 0.25)
const SHOE := Color(0.10, 0.11, 0.14)

func _ready() -> void:
    _build_body()

func _build_body() -> void:
    # Coordinates are relative to the feet; forward is -Z.
    _part("Torso", _capsule(0.31, 0.78), Vector3(0, 1.12, 0), JACKET)
    _part("Shirt collar", _sphere(0.13), Vector3(0, 1.55, -0.015), SHIRT)
    _part("Neck", _cylinder(0.085, 0.16), Vector3(0, 1.59, 0), SKIN)
    _part("Head", _sphere(0.235), Vector3(0, 1.86, -0.015), SKIN)
    _part("Hair cap", _sphere(0.245), Vector3(0, 2.00, 0.005), HAIR)
    _part("Hair fringe", _box(Vector3(0.32, 0.12, 0.10)), Vector3(0, 1.91, -0.205), HAIR)
    _part("Hair side L", _capsule(0.075, 0.30), Vector3(-0.205, 1.86, 0.015), HAIR)
    _part("Hair side R", _capsule(0.075, 0.30), Vector3(0.205, 1.86, 0.015), HAIR)

    # Simple face marks are intentionally restrained at prototype scale.
    _part("Eye L", _sphere(0.018), Vector3(-0.083, 1.87, -0.232), Color(0.12, 0.14, 0.18))
    _part("Eye R", _sphere(0.018), Vector3(0.083, 1.87, -0.232), Color(0.12, 0.14, 0.18))

    _part("Arm L", _capsule(0.105, 0.57), Vector3(-0.39, 1.13, 0), JACKET, Vector3(0, 0, -8))
    _part("Arm R", _capsule(0.105, 0.57), Vector3(0.39, 1.13, 0), JACKET, Vector3(0, 0, 8))
    _part("Hand L", _sphere(0.085), Vector3(-0.44, 0.79, -0.005), SKIN)
    _part("Hand R", _sphere(0.085), Vector3(0.44, 0.79, -0.005), SKIN)
    _part("Leg L", _capsule(0.125, 0.72), Vector3(-0.16, 0.43, 0), PANTS)
    _part("Leg R", _capsule(0.125, 0.72), Vector3(0.16, 0.43, 0), PANTS)
    _part("Shoe L", _box(Vector3(0.22, 0.12, 0.34)), Vector3(-0.16, 0.09, -0.055), SHOE)
    _part("Shoe R", _box(Vector3(0.22, 0.12, 0.34)), Vector3(0.16, 0.09, -0.055), SHOE)

func _part(label: String, mesh: Mesh, pos: Vector3, color: Color, rotation_deg: Vector3 = Vector3.ZERO) -> void:
    var node := MeshInstance3D.new()
    node.name = label
    node.mesh = mesh
    node.position = pos
    node.rotation_degrees = rotation_deg
    var material := StandardMaterial3D.new()
    material.albedo_color = color
    material.roughness = 0.78
    node.material_override = material
    add_child(node)

func _sphere(radius: float) -> SphereMesh:
    var mesh := SphereMesh.new()
    mesh.radius = radius
    mesh.height = radius * 2.0
    mesh.radial_segments = 16
    mesh.rings = 8
    return mesh

func _capsule(radius: float, height: float) -> CapsuleMesh:
    var mesh := CapsuleMesh.new()
    mesh.radius = radius
    mesh.height = height
    mesh.radial_segments = 12
    mesh.rings = 4
    return mesh

func _cylinder(radius: float, height: float) -> CylinderMesh:
    var mesh := CylinderMesh.new()
    mesh.top_radius = radius
    mesh.bottom_radius = radius
    mesh.height = height
    return mesh

func _box(size: Vector3) -> BoxMesh:
    var mesh := BoxMesh.new()
    mesh.size = size
    return mesh
