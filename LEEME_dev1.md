# Parte del Desarrollador 1: modelo de optimización

## Archivos

| Archivo | Qué es | Para quién |
|---|---|---|
| `plantilla_concierto.mzn` | Modelo MiniZinc completo con 5 marcadores de datos: `{{N}}`, `{{M}}`, `{{NOMBRES}}`, `{{X}}`, `{{Y}}` | Dev 2 (lo usa el generador) |
| `generador_referencia.py` | Parser de la entrada + llenado de la plantilla. Es el contrato entre el modelo y la GUI | Dev 2 (puede usarlo tal cual) |
| `seccion_modelo.tex` | Sección "El modelo del problema: descripción formal" para la plantilla IEEEtran | Informe |
| `ejemplos/` | Las dos entradas del enunciado y su `.mzn` generado | Dev 3 (primeras pruebas) |

## Decisiones del modelo (todo el equipo debe poder explicarlas)

1. **Equidad = brecha.** "Favorecer" significa que una ciudad queda mucho más cerca que otra, así que se minimiza dmax − dmin.
2. **Desempate = dmax.** Sin este segundo criterio, el concierto puede alejarse de todas las ciudades sin cambiar la brecha. Ejemplo: ciudades en (0,0), (4,0) y (10,0); todos los puntos (5, y) tienen la misma brecha.
3. **Objetivo con peso:** `(2N+1)·brecha + dmax`. Como dmax ≤ 2N, la brecha siempre manda (orden lexicográfico).
4. **Valor absoluto exacto** con una binaria y big-M = 2N. Si solo se usara dx ≥ |…|, el solver podría inflar la distancia de la ciudad más cercana para fingir equidad.
5. **No superposición = d[i] ≥ 1.** Funciona porque todo es entero: distancia 0 ⇔ misma posición.

## Contrato para la GUI (Dev 2)

- **Nombres con espacios** (como "La Unión", que sale en la tabla del enunciado): las **dos últimas** palabras de la línea son X e Y y todo lo anterior es el nombre.
- **Validaciones:**
  - N y M deben ser enteros.
  - Debe haber exactamente M líneas de ciudades.
  - Cada coordenada debe estar en 0..N.
  - No puede haber dos ciudades en la misma posición.
  - Debe quedar al menos una intersección libre: M < (N+1)².
- **El código generado es un solo `.mzn` (modelo + datos)**, para que se pueda copiar y pegar directamente en MiniZinc. No usar un `.dzn` aparte.
- Las comillas dentro de los nombres se escapan con `\"`.

## Resultados de validación (para Dev 3)

- Coincide con una búsqueda exhaustiva en **210 instancias aleatorias** (Gecode y COIN-BC): 0 errores.
- **Ejemplo del enunciado** (N = 12): concierto en **(5, 1)**, brecha 2, dmax 7.
- **Tabla 1** (N = 10): brecha 3 y dmax 4. Hay **3 óptimos empatados**: (1,7), (1,8) y (2,6).

**Tiempos medidos** (ciudades aleatorias, límite de 60 s):

| N | M | Gecode | COIN-BC | HiGHS | Chuffed |
|---|---|---|---|---|---|
| 10 | 4 | 0,1 s | 0,1 s | 0,1 s | 0,1 s |
| 100 | 20 | 0,1 s | 1,0 s | 0,1 s | 0,2 s |
| 1 000 | 50 | 27,3 s | 3,0 s | 0,7 s | 20,7 s |
| 10 000 | 100 | sin óptimo en 60 s | 5,3 s | 0,8 s | sin óptimo en 60 s |

**Conclusión:** para instancias grandes conviene un solver MIP (HiGHS o COIN-BC). Gecode es el solver por defecto del IDE y en tamaños grandes no termina.

**Ojo con Gecode:** imprime varias soluciones intermedias. La óptima es la última, justo antes de `==========`.

## Casos "extraños" para la sustentación

| Caso | Resultado | Explicación |
|---|---|---|
| Una sola ciudad | Concierto pegado a ella (distancia 1), brecha 0 | No puede quedar encima de la ciudad; lo más cerca posible es a distancia 1 |
| Dos ciudades en (0,0) y (10,10) | Sale (0,10), una esquina | Todos los puntos con x + y = 10 empatan (brecha 0, dmax 10); el solver devuelve uno cualquiera |
| Ciudades colineales (0,0), (4,0), (10,0) | (5,0), brecha 4 | Sin el desempate por dmax, cualquier (5, y) serviría |
| Una ciudad en el centro de una cruz simétrica | El concierto queda pegado al centro, en (4,5) | El centro está ocupado; el vecino es lo más equitativo posible |
| A(2,4), B(8,4), C(7,8), D(8,0), N = 9 | (6,3), brecha 3, dmax 6 | Con el orden inverso (dmax primero) saldría (7,4), con dmax 5 y brecha 4. El orden de los criterios importa en cerca del 1,7 % de los casos |
