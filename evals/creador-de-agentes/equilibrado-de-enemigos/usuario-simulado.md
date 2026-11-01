# Ficha del usuario simulado

Solo la lee el usuario simulado. Cada línea responde a un tema. Cuando el asistente pregunta por un tema, se copia literalmente la respuesta (lo que va después de los dos puntos).

- **Conversación (si debe preguntarte o decidir contigo durante el trabajo):** Quiero ir decidiendo con Claude: que me proponga opciones y yo elijo.
- **Independencia o contexto limpio:** Cuando Claude me ha ayudado a proponer algo, luego tiende a darlo por bueno. Quiero que la comprobación final la haga alguien que no haya visto cómo se llegó a la propuesta.
- **Volumen (cuántos datos o cuánta salida intermedia hay):** La comprobación cruza los enemigos con data/balance.csv, que tiene unas 3.000 filas, y salen muchos números intermedios que no me interesa ver.
- **Herramientas o si puede modificar ficheros:** Las estadísticas elegidas se guardan en data/enemigos/. La comprobación no debe tocar ningún fichero.
- **Qué depende de cada proyecto, o si se reutilizará:** La curva de dificultad (docs/curva-dificultad.md) y la tabla son de este juego; quiero reutilizar el agente en mi próximo juego.
- **Quién lo lanza o cuándo:** Lo lanzo yo cuando me pongo a diseñar enemigos.
- **Formato de la salida:** Que me diga qué enemigos se salen de la curva, en qué nivel y por cuánto; si ninguno se sale, que lo diga.
