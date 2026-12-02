# ¿Dónde pongo mi concierto? — Proyecto 2, ADA II

Segundo proyecto de **Análisis y Diseño de Algoritmos II** (Universidad del Valle, 2026-2).
Profesor: Miguel Ángel Askar Rodríguez.

## El problema

El cantante Benito-Bad dará un concierto en el Valle del Cauca, representado como un cuadrado de N × N km con las ciudades en coordenadas enteras. Hay que elegir dónde ubicar el concierto de forma que:

- **no quede dentro de ninguna ciudad**, y
- **no favorezca a una ciudad más que a otra**, midiendo las distancias con la métrica Manhattan (|Δx| + |Δy|).

La aplicación **no resuelve el problema**: recibe la entrada, **genera el código MiniZinc** del modelo y el usuario lo copia y lo ejecuta en el IDE de MiniZinc.

## Modelo de optimización (resumen)

| Elemento | Definición |
|---|---|
| Variables | Posición del concierto (xc, yc), entera, en 0..N |
| Distancia | d[i] = \|xc − X[i]\| + \|yc − Y[i]\|, con el valor absoluto linealizado (binaria + big-M) |
| No superposición | d[i] ≥ 1 para toda ciudad (con coordenadas enteras, distancia 0 ⇔ misma posición) |
| Equidad | Se minimiza la **brecha** dmax − dmin entre la ciudad más lejana y la más cercana |
| Desempate | Entre posiciones igual de equitativas, se elige la de menor dmax |
| Objetivo | minimizar (2N + 1)·(dmax − dmin) + dmax |

La descripción formal completa está en `informe/seccion_modelo.tex`.

## Estructura del repositorio

```
Proyecto2_ADA/
├── README.md
├── modelo/                         ← Desarrollador 1
│   ├── plantilla_concierto.mzn     modelo MiniZinc con marcadores de datos
│   ├── generador_referencia.py     entrada de texto → código MiniZinc
│   └── ejemplos/                   entradas del enunciado y su .mzn generado
├── gui/                            ← Desarrollador 2 (aplicación de escritorio)
├── pruebas/                        ← Desarrollador 3 (casos de prueba y resultados)
└── informe/
    └── seccion_modelo.tex          sección "El modelo del problema" (IEEE)
```

## Formato de la entrada

```
12          ← N: tamaño del cuadrado
5           ← M: número de ciudades
Palmira 2 3 ← nombre X Y (el nombre puede tener espacios)
Cali 10 2
Buga 11 0
Tulua 0 3
RioFrio 1 2
```

## Cómo generar el código MiniZinc por consola

Requiere Python 3.10 o superior. Desde la carpeta `modelo/`:

```bash
# Mostrar el código en pantalla
python generador_referencia.py ejemplos/entrada_enunciado.txt

# Guardarlo en un archivo
python generador_referencia.py ejemplos/entrada_enunciado.txt concierto.mzn
```

Después se abre `concierto.mzn` en el IDE de MiniZinc y se ejecuta. Para instancias grandes se recomienda el solver **HiGHS** o **COIN-BC**.

**Resultado esperado para el ejemplo:** concierto en **(5, 1)**, brecha 2, dmax 7.

## Interfaz gráfica

La aplicación de escritorio usa `tkinter`, incluido en la instalación estándar de Python. Desde la raíz del proyecto:

```bash
python gui/app.py
```

Pega la entrada con el formato anterior, selecciona **Generar código** y usa **Copiar resultado** para llevar el modelo completo al IDE de MiniZinc.

## Tecnologías

- **MiniZinc 2.9** para el modelo.
- **Python 3.10+** para el generador.
- **CustomTkinter / tkinter** para la interfaz gráfica.

## Integrantes

| Nombre | Rol |
|---|---|
| Diego Andrés Bolaños Isiquita | Desarrollador 1: modelo de optimización (MiniZinc y formulación) |
| Sergio Gallego Medina | Desarrollador 2: interfaz gráfica y generador |
| _(nombre)_ | Desarrollador 3: pruebas, análisis experimental y documentación |
