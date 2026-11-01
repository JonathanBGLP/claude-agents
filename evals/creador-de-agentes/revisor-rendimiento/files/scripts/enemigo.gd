extends CharacterBody2D

@export var velocidad := 80.0

func _physics_process(delta):
	var jugador = get_tree().get_nodes_in_group("jugador")[0]
	var direccion = (jugador.global_position - global_position).normalized()
	velocity = direccion * velocidad
	$Sprite.flip_h = direccion.x < 0
	move_and_slide()
