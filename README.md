# Maze Solver — Proyecto 2 IA

Este proyecto es una aplicación completa en Python que implementa, visualiza y compara algoritmos de búsqueda clásica (Informada y No Informada) para encontrar la ruta óptima dentro de un laberinto en forma de matriz. 

El sistema incluye una interfaz gráfica bidimensional con animaciones en tiempo real y una tabla comparativa, así como una versión rápida de consola (CLI).

## Algoritmos Implementados
- **Búsqueda en Amplitud (BFS)** - No informada (Garantiza el camino más corto).
- **Búsqueda en Profundidad (DFS)** - No informada.
- **Búsqueda Voraz (Greedy Best-First Search)** - Informada (Usa heurísticas).
- **Algoritmo A*** - Informada (Garantiza el camino más corto evaluando costo real + heurística).

### Heurísticas Disponibles:
- **Distancia Euclidiana:** Calcula la distancia en línea recta hacia la meta.
- **Distancia de Manhattan:** Calcula la distancia en bloques verticales y horizontales hacia la meta.

## Estructura de los Laberintos
Los laberintos se procesan desde archivos de texto plano (`.txt`) donde cada carácter conforma la cuadrícula de mapa:
* `0`: Camino libre.
* `1`: Pared (obstáculo infranqueable).
* `2`: Punto de inicio (Start).
* `3`: Punto de meta (Exit).

*La prioridad estricta de orden en la exploración del agente es: Arriba, Derecha, Abajo, Izquierda.*

## Requisitos de Instalación

El proyecto hace uso de Python (3.7+) y únicamente requiere la librería **Pygame** para la interfaz gráfica.

Puedes instalar las dependencias con el siguiente comando en la raíz del proyecto:
```bash
pip install -r requirements.txt
```

## Instrucciones de Uso

Existen dos modos principales para probar los algoritmos y visualizar los resultados:

### 1. Interfaz Gráfica (Sugerido - Puntos Extra)
La Interfaz Gráfica generada con Pygame permite visualizar cómo el algoritmo expande el espacio matemático y busca el destino en tiempo real. 

Para ejecutarla:
```bash
python3 main.py
```

**Controles en la UI**:
* **< / > (Parte Injerior)**: Cambia rápidamente entre todos los archivos `.txt` presentes en la carpeta sin utilizar ventanas nativas.
* **Ejecutar (Espacio)**: Inicia el algoritmo elegido con reproducción visual.
* **Limpiar (R)**: Borra la memoria del laberinto para visualizar con otro algoritmo limpio.
* **Resolver (Todos) (A)**: Evalúa todos los algoritmos disponibles simultáneamente rellenando la tabla comparativa con las métricas finales (Camino, Nodos, Tiempo y Branching Factor).
* **Inicio Random**: Transporta el punto de inicio `2` de forma aleatoria a cualquier celda libre en todo el laberinto, para observar cómo cambian los tiempos y la ruta frente a nuevas condiciones de espacio.
* **Velocidad de Animación**: Controla cuántos nodos por frame procesa internamente. Útil para laberintos enormes.

### 2. Modo Consola (CLI)
Calcula e imprime rápidamente la información tabular para todos los algoritmos sobre el mismo archivo en terminal puro:
```bash
python3 main.py --cli nombre_del_laberinto.txt
```

## Estructura del Código
* `maze.py`: Lógica de análisis de los `.txt` (Parseo) y módulo de generación de vecinos bajo el orden definido. 
* `algorithms.py`: Núcleo de la inteligencia artificial. Contiene generadores lógicos (`yield`) diseñados para retornar el evento actual y que pueda reproducirse de manera agnóstica a Pygame.
* `gui.py`: Módulo de renderizado de la interfaz gráfica y panel de comparativas.
* `main.py`: Arranque lógico, detecta flags de CLI.

## Análisis de las Métricas y Resultados (Teoría)
El proyecto evalúa rigurosamente en la pantalla del comparador:
* **Largo de la Solución**: Medida de optimización. `A*` y `BFS` logran obtener la ruta óptima de menor pasos.
* **Nodos Explorados**: Total de coordenadas recorridas antes de tocar la bandera de salida.
* **Tiempo de Ejecución**: Segundos consumidos estrictamente por los ciclos del algoritmo para completarse por sí solos.
* **Branching Factor Efectivo**: Aproximación del factor de ramificación medio de expansión del hardware usado, estimado resolviendo iterativamente fórmulas de crecimiento polinómico `N = (b^(d+1) - 1) / (b - 1)`.
