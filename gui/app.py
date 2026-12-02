"""Interfaz de escritorio para generar modelos MiniZinc de conciertos."""
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from modelo.generador_referencia import generar_mzn


class GeneradorConciertoApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Generador MiniZinc | ¿Dónde pongo mi concierto?")
        self.root.geometry("1050x760")
        self.root.minsize(720, 560)
        self.root.configure(bg="#f3f5f8")

        style = ttk.Style()
        style.configure("TFrame", background="#f3f5f8")
        style.configure("Title.TLabel", background="#f3f5f8", foreground="#172033",
                        font=("Segoe UI", 19, "bold"))
        style.configure("Hint.TLabel", background="#f3f5f8", foreground="#526078",
                        font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#f3f5f8", foreground="#24334d",
                        font=("Segoe UI", 11, "bold"))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 8))

        container = ttk.Frame(root, padding=24)
        container.grid(row=0, column=0, sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(3, weight=1)
        container.rowconfigure(6, weight=2)

        ttk.Label(container, text="Generador de código MiniZinc",
                  style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            container,
            text="Ingresa el tamaño del cuadrado, la cantidad de ciudades y sus coordenadas.",
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(5, 16))

        ttk.Label(container, text="Entrada (N, M y una ciudad por línea)",
                  style="Section.TLabel").grid(row=2, column=0, sticky="w", pady=(0, 6))
        self.input_text = tk.Text(
            container, height=9, wrap="none", undo=True,
            font=("Consolas", 10), bg="#ffffff", fg="#172033",
            insertbackground="#172033", relief="solid", borderwidth=1,
            padx=10, pady=8,
        )
        self._input_placeholder = "Ejemplo:\n12\n2\nLa Unión 1 9\nCali 3 9"
        self._placeholder_visible = True

        self.input_text.insert("1.0", self._input_placeholder)
        self.input_text.configure(fg="#8a94a6")
        self.input_text.bind("<FocusIn>", self._clear_placeholder)
        self.input_text.bind("<FocusOut>", self._restore_placeholder)
        self.input_text.grid(row=3, column=0, sticky="nsew", pady=(0, 12))

        actions = ttk.Frame(container)
        actions.grid(row=4, column=0, sticky="ew", pady=(0, 12))
        ttk.Button(
            actions, text="Generar código", style="Action.TButton",
            command=self.procesar_entrada,
        ).pack(side="left")
        ttk.Button(
            actions, text="Copiar resultado", style="Action.TButton",
            command=self.copiar_resultado,
        ).pack(side="left", padx=(10, 0))
        ttk.Button(
            actions, text="Limpiar", style="Action.TButton",
            command=self.limpiar_entradas,
        ).pack(side="left", padx=(10, 0))
        self.status = ttk.Label(actions, text="Listo", style="Hint.TLabel")
        self.status.pack(side="right", padx=4)

        ttk.Label(container, text="Código MiniZinc generado",
                  style="Section.TLabel").grid(row=5, column=0, sticky="w", pady=(0, 6))
        self.output_text = tk.Text(
            container, height=18, wrap="none", undo=True,
            font=("Consolas", 10), bg="#ffffff", fg="#172033",
            insertbackground="#172033", relief="solid", borderwidth=1,
            padx=10, pady=8,
        )
        self.output_text.grid(row=6, column=0, sticky="nsew")

    def procesar_entrada(self) -> None:
        texto = self.input_text.get("1.0", "end-1c")
        try:
            codigo = generar_mzn(texto)
        except (ValueError, OSError) as error:
            self.output_text.delete("1.0", tk.END)
            self.status.configure(text="No se pudo generar el código")
            messagebox.showerror("Entrada no válida", str(error), parent=self.root)
            return
        if self._placeholder_visible:
            messagebox.showinfo("Entrada vacía", "Escribe los datos de las ciudades primero.")
            return
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", codigo)
        self.status.configure(text="Código generado correctamente")

    def copiar_resultado(self) -> None:
        codigo = self.output_text.get("1.0", "end-1c")
        if not codigo:
            messagebox.showinfo(
                "Sin resultado", "Primero genera el código MiniZinc.",
                parent=self.root,
            )
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(codigo)
        self.root.update_idletasks()
        self.status.configure(text="Código copiado al portapapeles")

    def limpiar_entradas(self) -> None:
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert("1.0", self._input_placeholder)
        self.input_text.configure(fg="#8a94a6")
        self._placeholder_visible = True
        self.output_text.delete("1.0", tk.END)
        self.status.configure(text="Listo")

    def _clear_placeholder(self, _event=None) -> None:
        if self._placeholder_visible:
            self.input_text.delete("1.0", tk.END)
            self.input_text.configure(fg="#172033")
            self._placeholder_visible = False

    def _restore_placeholder(self, _event=None) -> None:
        if not self.input_text.get("1.0", "end-1c").strip():
            self.input_text.insert("1.0", self._input_placeholder)
            self.input_text.configure(fg="#8a94a6")
            self._placeholder_visible = True

def main() -> None:
    root = tk.Tk()
    GeneradorConciertoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
