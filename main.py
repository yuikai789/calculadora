import sys
import os

if sys.platform == "win32" and not os.environ.get("CALC_DEBUG"):
    try:
        import ctypes
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 0)
    except Exception:
        pass

import tkinter as tk
from tkinter import ttk

from conversion import ConversionTab
from matematicas import MatematicasTab
from fisica import FisicaTab
from tiempo import TiempoTab
from finanzas import FinanzasTab
from tema import Tema, ACENTOS, PALETAS

ATAJOS = {
    "<Control-1>": 0,
    "<Control-2>": 1,
    "<Control-3>": 2,
    "<Control-4>": 3,
    "<Control-5>": 4,
    "<Alt-1>": 0,
    "<Alt-2>": 1,
    "<Alt-3>": 2,
    "<Alt-4>": 3,
    "<Alt-5>": 4,
}


def main():
    root = tk.Tk()
    root.title("Calculadora")
    tema = Tema()
    tema.aplicar(root)
    try:
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.argv[0])))
        ruta_icono = os.path.join(base, "icono.ico")
        if os.path.exists(ruta_icono):
            root.iconbitmap(ruta_icono)
    except Exception:
        pass
    root.update_idletasks()
    root.minsize(760, 560)
    root.geometry("760x560")
    crear_aplicacion(root, tema)
    root.mainloop()


def crear_aplicacion(root, tema):
    """Construye el header, las pestañas y los atajos. Devuelve el notebook."""
    header = ttk.Frame(root)
    header.pack(side="top", fill="x", padx=20, pady=(16, 0))
    header.columnconfigure(0, weight=1)
    ttk.Label(header, text="Calculadora", style="Header.TLabel").grid(row=0, column=0, sticky="w")
    ttk.Label(header, text="Conversión · Matemáticas · Física · Tiempo · Finanzas",
              style="Sub.TLabel").grid(row=1, column=0, sticky="w", pady=(2, 0))

    controles = ttk.Frame(header)
    controles.grid(row=0, column=1, rowspan=2, sticky="e")
    ttk.Label(controles, text="Tema", style="Sub.TLabel").grid(row=0, column=0, padx=(0, 6))
    modo_var = tk.StringVar(value=tema.modo)
    acento_var = tk.StringVar(value=tema.acento)
    cb_modo = ttk.Combobox(controles, textvariable=modo_var, state="readonly",
                           values=list(PALETAS.keys()), width=8)
    cb_modo.grid(row=0, column=1, padx=(0, 8))
    ttk.Label(controles, text="Acento", style="Sub.TLabel").grid(row=0, column=2, padx=(0, 6))
    cb_acento = ttk.Combobox(controles, textvariable=acento_var, state="readonly",
                             values=list(ACENTOS.keys()), width=9)
    cb_acento.grid(row=0, column=3)

    def _cambiar_tema(*_):
        tema.actualizar(modo=modo_var.get(), acento=acento_var.get())
        tema.aplicar(root)

    cb_modo.bind("<<ComboboxSelected>>", _cambiar_tema)
    cb_acento.bind("<<ComboboxSelected>>", _cambiar_tema)

    nb = ttk.Notebook(root)
    tab_conv = ConversionTab(nb, tema=tema)
    tab_mat = MatematicasTab(nb, tema=tema)
    tab_fis = FisicaTab(nb, tema=tema)
    tab_tie = TiempoTab(nb, tema=tema)
    tab_fin = FinanzasTab(nb, tema=tema)
    nb.add(tab_conv, text="  Conversión  ")
    nb.add(tab_mat, text="  Matemáticas  ")
    nb.add(tab_fis, text="  Física  ")
    nb.add(tab_tie, text="  Tiempo  ")
    nb.add(tab_fin, text="  Finanzas  ")
    nb.pack(fill="both", expand=True, padx=16, pady=8)

    def _cambiar(tecla):
        nb.select(ATAJOS[tecla])
        return "break"

    def _tab_siguiente(e=None):
        nb.select((nb.index("current") + 1) % 5)
        return "break"

    for tecla in ATAJOS:
        root.bind_all(tecla, _cambiar)
    root.bind_all("<Control-Tab>", _tab_siguiente)

    estado = tk.StringVar()
    lbl_estado = ttk.Label(root, textvariable=estado, style="Sub.TLabel")
    lbl_estado.pack(side="bottom", anchor="w", padx=20, pady=(0, 10))
    estado.set("Atajos: Ctrl/Alt+1..5 pestañas · Ctrl+Tab siguiente · Enter calcula · Esc limpia · Tema personalizable")

    return nb


if __name__ == "__main__":
    main()
