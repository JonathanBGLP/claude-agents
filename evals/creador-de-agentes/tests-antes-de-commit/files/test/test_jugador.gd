extends GutTest

func test_la_vida_no_baja_de_cero():
	var jugador = preload("res://scripts/jugador.gd").new()
	jugador.recibir_dano(9999)
	assert_eq(jugador.vida, 0)
	jugador.free()
