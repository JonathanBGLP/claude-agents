# Reglas de rendimiento

1. Nada de `get_node()` ni `$Nodo` dentro de `_process` o `_physics_process`: guarda la referencia en `_ready` con `@onready`.
2. No crees objetos (`new()`, `instantiate()`) en cada fotograma: usa un pool.
3. Las búsquedas en grupos (`get_tree().get_nodes_in_group()`) solo en señales o temporizadores, nunca en cada fotograma.

Última revisión: 2026-10-20.
