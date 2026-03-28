```
Proyecto # 2
Maze Solver
```
**Fecha de entrega: 23 de marzo**

**Modalidad de entrega: Individual**

**Objetivo** :

El objetivo de este proyecto es implementar y comparar diferentes algoritmos de
búsqueda informada y no informada para resolver laberintos. Se analizará el
desempeño de cada algoritmo en términos de la longitud de la solución encontrada, la
cantidad de nodos explorados y el tiempo de ejecución. Además, se evaluará el
branching factor de cada algoritmo y heurística mediante la simulación de distintos
puntos de partida aleatorios dentro del mismo laberinto.

**Descripción del Laberinto:**

El laberinto estará representado en un archivo de texto (.txt) de 128x128 caracteres,
donde:

- '0' representa caminos libres.
- '1' representa paredes.
- '2' representa los puntos de partida.
- '3' representa los puntos de salida.

Jerarquía de movimientos: Arriba, Derecha, Abajo, Izquierda.

**Metodología:**

1. Implementación de Algoritmos: Se implementarán diferentes algoritmos de
    búsqueda, tanto informada como no informada. Entre los algoritmos
    considerados están:
       o Breadth First Search (BFS)
       o Depth First Search (DFS)
       o Greedy First Search
       o A*


```
Con distintas heurísticas:
o Distancia euclidiana
o Distancia de Manhattan
```
2. Comparación de Desempeño: Cada algoritmo se ejecutará de 2 maneras:
    o Caso base establecido en los documentos adjuntos
    o Simulación diferentes puntos de partida seleccionados aleatoriamente
       dentro del mismo laberinto.
Se medirá:
o El largo del camino desde el punto de partida hasta la solución.
o La cantidad de nodos explorados hasta encontrar la solución.
o El tiempo de ejecución para cada caso.
o Branching factor para cada algoritmo desde distintas distancias.

**Entregables**

1. Reporte escrito:

Fecha de entrega: 27 de marzo 23:

Contenido:

```
o Resultados obtenidos presentados de manera clara y ordenada.
o Discusión de implementación y de resultados.
§ ¿Qué desafíos de implementación presentó cada algoritmo?
§ ¿En qué casos es mejor cada algoritmo en comparación con el resto?
Justifique.
§ ¿Cómo interpreta los resultados de las métricas obtenidas?
§ ¿Encontró soluciones óptimas?
o Código:
§ Link a repositorio público donde se pueda consultar su código. Debe
estar bien documentado y ser legible de manera que pueda entenderse
de manera simple.
```

2. Herramienta de uso manual

El lunes 2 3 de marzo durante el periodo de clase tendremos una presentación donde
debe cargar 2 laberintos que se liberarán en ese momento y su interfaz debe
presentar:

```
o Cantidad de nodos visitados
o Largo del camino solución
o Tiempo de ejecución
```
Debe utilizar todos los algoritmos para resolverlo y presentar sus resultados.

**Puntos extra**

Adicionalmente a la interfaz de texto, se puntuará con + 25 puntos de proyecto (
puntos netos) la mejor interfaz gráfica. Esto puede incluir (pero no se limita a) las
siguientes características:

- Resolución en tiempo real
- Presentación de solución final
- Presentación clara de resultados

**Rúbrica**

```
PUNTOS
PRESENTACIÓN EN VIVO
BFS 7.5 pts
DFS 7.5 pts
Greedy 10 pts
A* 10 pts
Heurísticas 5 pts
REPORTE
Resultados 20 pts
Discusión 40 pts
TOTAL
100 pts
```

