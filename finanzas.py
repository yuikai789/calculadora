import tkinter as tk
from tkinter import ttk
from conversion import formato, sufijo_leible

CALCULADORAS = {
    "Interés simple": {
        "params": [("Capital (C)", "€"), ("Tasa anual (i)", "%"), ("Tiempo (t)", "años")],
        "target": "Interés",
        "calcular": lambda o: o["Capital (C)"] * o["Tasa anual (i)"] / 100.0 * o["Tiempo (t)"],
        "extra": lambda o: f"Total: {formato(o['Capital (C)'] * (1 + o['Tasa anual (i)'] / 100.0 * o['Tiempo (t)']))} €",
    },
    "Interés compuesto": {
        "params": [("Capital (C)", "€"), ("Tasa anual (i)", "%"), ("Años (n)", "")],
        "target": "Monto final",
        "calcular": lambda o: o["Capital (C)"] * (1 + o["Tasa anual (i)"] / 100.0) ** o["Años (n)"],
        "extra": lambda o: f"Interés: {formato(o['Capital (C)'] * ((1 + o['Tasa anual (i)'] / 100.0) ** o['Años (n)'] - 1))} €",
    },
    "IVA": {
        "params": [("Precio", "€"), ("IVA", "%")],
        "target": "Precio con IVA",
        "calcular": lambda o: o["Precio"] * (1 + o["IVA"] / 100.0),
        "extra": lambda o: f"IVA aplicado: {formato(o['Precio'] * o['IVA'] / 100.0)} €",
    },
    "Porcentaje": {
        "params": [("Valor", ""), ("Porcentaje", "%")],
        "target": "Resultado",
        "calcular": lambda o: o["Valor"] * o["Porcentaje"] / 100.0,
        "extra": lambda o: f"{formato(o['Porcentaje'])}% de {formato(o['Valor'])}",
    },
    "Proporción / Regla de tres": {
        "params": [("a", ""), ("b", ""), ("c", ""), ("d (incógnita)", "?")],
        "target": "d",
        "calcular": lambda o: o["b"] * o["c"] / o["a"],
        "extra": lambda o: f"{formato(o['a'])} → {formato(o['b'])} = {formato(o['c'])} → x",
    },
    "Cotización / Divisa (fija)": {
        "params": [("Cantidad", ""), ("Tasa (1 → 2)", "")],
        "target": "Resultado",
        "calcular": lambda o: o["Cantidad"] * o["Tasa (1 → 2)"],
        "extra": lambda o: "× tasas fijas manuales",
    },
    "Descuento": {
        "params": [("Precio", "€"), ("Descuento", "%")],
        "target": "Precio final",
        "calcular": lambda o: o["Precio"] * (1 - o["Descuento"] / 100.0),
        "extra": lambda o: f"Ahorro: {formato(o['Precio'] * o['Descuento'] / 100.0)} €",
    },
    "Margen": {
        "params": [("Costo", "€"), ("Precio venta", "€")],
        "target": "Margen",
        "calcular": lambda o: (o["Precio venta"] - o["Costo"]) / o["Costo"] * 100.0,
        "extra": lambda o: f"Ganancia: {formato(o['Precio venta'] - o['Costo'])} €",
    },
}


class FinanzasTab(ttk.Frame):
    def __init__(self, master, tema=None):
        super().__init__(master, padding=16)
        self.tema = tema
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self.calc = tk.StringVar()
        self.resultado = tk.StringVar(value="")
        self._calc_job = None

        ttk.Label(self, text="Calculadora", style="Sub.TLabel").grid(row=0, column=0, sticky="w")
        cb = ttk.Combobox(self, textvariable=self.calc, state="readonly",
                          values=list(CALCULADORAS.keys()), width=36)
        cb.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        cb.bind("<<ComboboxSelected>>", lambda e: self._on_calc())

        self.panel = ttk.Frame(self, style="Card.TFrame", padding=12)
        self.panel.grid(row=2, column=0, sticky="nsew")
        self.panel.columnconfigure(1, weight=1)

        self.entradas = {}

        ttk.Label(self, text="Resultado", style="Sub.TLabel").grid(row=3, column=0, sticky="w", pady=(16, 4))
        self.lbl_resultado = ttk.Label(self, textvariable=self.resultado, style="Resultado.TLabel", anchor="e")
        self.lbl_resultado.grid(row=4, column=0, sticky="ew")

        self.calc.set(list(CALCULADORAS.keys())[0])
        self._on_calc()
        if self.tema:
            self.tema.registrar(self._aplicar_tema)
            self._aplicar_tema(self.tema)

    def _aplicar_tema(self, tema):
        self.lbl_resultado.configure(background=tema.c("PANEL"))

    def _on_calc(self, *_):
        for w in self.panel.winfo_children():
            w.destroy()
        self.entradas = {}

        datos = CALCULADORAS[self.calc.get()]
        for fila, (nombre, unidad) in enumerate(datos["params"]):
            ttk.Label(self.panel, text=nombre, style="Simbolo.TLabel", width=18).grid(
                row=fila, column=0, sticky="w", padx=(0, 8), pady=3)
            var = tk.StringVar()
            entry = ttk.Entry(self.panel, textvariable=var, font=("Consolas", 12))
            entry.grid(row=fila, column=1, sticky="ew", padx=(0, 8), pady=3)
            entry.bind("<Return>", lambda e: self._calcular())
            var.trace_add("write", self._programar_calculo)
            ttk.Label(self.panel, text=unidad, style="Unidad.TLabel", width=6).grid(
                row=fila, column=2, sticky="w")
            self.entradas[nombre] = var

        n = len(datos["params"])
        ttk.Button(self.panel, text="Calcular", command=self._calcular).grid(
            row=n + 1, column=1, sticky="w", padx=8, pady=(10, 0))

    def _programar_calculo(self, *_):
        if self._calc_job:
            try:
                self.after_cancel(self._calc_job)
            except Exception:
                pass
        self._calc_job = self.after(80, self._calcular)

    def _calcular(self, *_):
        self._calc_job = None
        datos = CALCULADORAS[self.calc.get()]
        valores = {}
        for nombre, var in self.entradas.items():
            texto = var.get().strip()
            if not texto:
                self.resultado.set("—")
                return
            try:
                valores[nombre] = float(texto.replace(",", "."))
            except ValueError:
                self.resultado.set("Error")
                return
        try:
            r = datos["calcular"](valores)
        except (ZeroDivisionError, ValueError, TypeError, OverflowError):
            self.resultado.set("Error")
            return
        try:
            rf = float(r)
        except (TypeError, ValueError, OverflowError):
            self.resultado.set("Error")
            return
        if rf != rf or rf in (float("inf"), float("-inf")):
            self.resultado.set("Error")
            return
        msg = f"{datos['target']} = {formato(r)}"
        msg += sufijo_leible(r)
        if "extra" in datos:
            try:
                msg += "    ·    " + datos["extra"](valores)
            except Exception:
                pass
        self.resultado.set(msg)
