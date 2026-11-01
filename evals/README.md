# evals

Pruebas de los agentes. Una carpeta por agente:

```
evals/
  nombre-del-agente/
    evals.json      casos de prueba (formato del skill-creator)
    baseline/       resultados de referencia de cada versión
```

Una versión nueva de un agente solo sustituye a la anterior si las pruebas, el comparador ciego y el usuario dicen que es mejor.
