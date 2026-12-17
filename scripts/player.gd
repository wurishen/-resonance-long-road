extends CharacterBody3D

const MOVE_SPEED := 5.2
const ACCELERATION := 18.0
const GRAVITY := 20.0

@onready var camera_pivot: Node3D = $CameraPivot

func _physics_process(delta: float) -> void:
    var input_vector := Vector2(
        Input.get_action_strength("move_right") - Input.get_action_strength("move_left"),
        Input.get_action_strength("move_back") - Input.get_action_strength("move_forward")
    )
    input_vector = input_vector.normalized()

    var camera_basis := camera_pivot.global_transform.basis
    var forward := -camera_basis.z
    var right := camera_basis.x
    var direction := (right * input_vector.x + forward * input_vector.y)
    direction.y = 0
    direction = direction.normalized()

    velocity.x = move_toward(velocity.x, direction.x * MOVE_SPEED, ACCELERATION * delta)
    velocity.z = move_toward(velocity.z, direction.z * MOVE_SPEED, ACCELERATION * delta)

    if not is_on_floor():
        velocity.y -= GRAVITY * delta
    else:
        velocity.y = 0

    move_and_slide()

    if direction.length() > 0.1:
        var target_angle := atan2(direction.x, direction.z)
        rotation.y = lerp_angle(rotation.y, target_angle, 9.0 * delta)
