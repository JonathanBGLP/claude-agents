extends CharacterBody2D

@export var velocidad := 120.0
@onready var sprite: Sprite2D = $Sprite

func _physics_process(delta):
	var entrada = Input.get_vector("izquierda", "derecha", "arriba", "abajo")
	velocity = entrada * velocidad
	if entrada.x != 0:
		sprite.flip_h = entrada.x < 0
	move_and_slide()
