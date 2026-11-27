"""
Generador de referencia: texto de entrada -> código MiniZinc completo.

Es el "contrato" entre el modelo (Dev 1) y la GUI (Dev 2): muestra cómo leer la
entrada y cómo llenar los marcadores de plantilla_concierto.mzn. Dev 2 puede
usar estas funciones tal cual dentro de la aplicación o reescribirlas.

Uso por consola:
    python generador_referencia.py entrada.txt               (muestra el código)
    python generador_referencia.py entrada.txt concierto.mzn  (lo guarda)
"""
import sys
from pathlib import Path

PLANTILLA = Path(__file__).with_name("plantilla_concierto.mzn")


def parsear_entrada(texto: str):
    """Devuelve (N, ciudades) con ciudades = [(nombre, x, y), ...].
    Lanza ValueError con un mensaje claro si la entrada no es válida."""
    lineas = [l.strip() for l in texto.strip().splitlines() if l.strip()]
    if len(lineas) < 2:
        raise ValueError("Faltan líneas: se esperan N, M y luego M ciudades.")
    try:
        n = int(lineas[0])
        m = int(lineas[1])
    except ValueError:
        raise ValueError("Las dos primeras líneas deben ser enteros (N y M).")
    if n < 0 or m < 1:
        raise ValueError("N debe ser >= 0 y M >= 1.")
    if len(lineas) - 2 != m:
        raise ValueError(f"Se indicaron M = {m} ciudades pero hay {len(lineas) - 2} líneas de ciudades.")

    ciudades, vistas = [], set()
    for k, linea in enumerate(lineas[2:], start=3):
        partes = linea.split()
        if len(partes) < 3:
            raise ValueError(f"Línea {k}: se espera 'Nombre X Y'.")
        # Las dos últimas palabras son X e Y; todo lo anterior es el nombre
        # (así funcionan nombres con espacios, como "La Unión").
        nombre = " ".join(partes[:-2])
        try:
            x, y = int(partes[-2]), int(partes[-1])
        except ValueError:
            raise ValueError(f"Línea {k}: X e Y deben ser enteros.")
        if not (0 <= x <= n and 0 <= y <= n):
            raise ValueError(f"Línea {k}: {nombre} ({x}, {y}) está fuera del cuadrado 0..{n}.")
        if (x, y) in vistas:
            raise ValueError(f"Línea {k}: ya hay una ciudad en ({x}, {y}).")
        vistas.add((x, y))
        ciudades.append((nombre, x, y))

    if m >= (n + 1) ** 2:
        raise ValueError("Todas las intersecciones están ocupadas: no hay dónde poner el concierto.")
    return n, ciudades


def _cadena_mzn(s: str) -> str:
    """Escapa un nombre para usarlo como string de MiniZinc."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def generar_mzn(texto: str) -> str:
    """Texto del TextArea de entrada -> código MiniZinc listo para copiar."""
    n, ciudades = parsear_entrada(texto)
    plantilla = PLANTILLA.read_text(encoding="utf-8")
    reemplazos = {
        "{{N}}": str(n),
        "{{M}}": str(len(ciudades)),
        "{{NOMBRES}}": ", ".join(_cadena_mzn(c[0]) for c in ciudades),
        "{{X}}": ", ".join(str(c[1]) for c in ciudades),
        "{{Y}}": ", ".join(str(c[2]) for c in ciudades),
    }
    for marcador, valor in reemplazos.items():
        plantilla = plantilla.replace(marcador, valor)
    return plantilla


USO = """Uso:
  python generador_referencia.py ENTRADA.txt              -> muestra el código MiniZinc en pantalla
  python generador_referencia.py ENTRADA.txt SALIDA.mzn   -> lo guarda en SALIDA.mzn

Ejemplo:
  python generador_referencia.py ejemplos/entrada_enunciado.txt concierto.mzn
"""

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(USO)
        sys.exit(1)
    entrada = Path(sys.argv[1])
    if not entrada.exists():
        sys.exit(f"No se encontró el archivo de entrada: {entrada}")
    try:
        codigo = generar_mzn(entrada.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"Entrada inválida: {e}")
    if len(sys.argv) >= 3:
        Path(sys.argv[2]).write_text(codigo, encoding="utf-8")
        print(f"Listo: código MiniZinc guardado en {sys.argv[2]}")
    else:
        print(codigo)