import math
import tkinter as tk
from tkinter import ttk
from conversion import formato, sufijo_leible

FORMULAS = {
    "Velocidad  v = d / t": {
        "params": [("v", "m/s"), ("d", "m"), ("t", "s")],
        "solve": {
            "v": lambda o: o["d"] / o["t"],
            "d": lambda o: o["v"] * o["t"],
            "t": lambda o: o["d"] / o["v"],
        },
        "target": "v",
    },
    "Fuerza  F = m · a": {
        "params": [("F", "N"), ("m", "kg"), ("a", "m/s²")],
        "solve": {
            "F": lambda o: o["m"] * o["a"],
            "m": lambda o: o["F"] / o["a"],
            "a": lambda o: o["F"] / o["m"],
        },
        "target": "F",
    },
    "Peso  W = m · g": {
        "params": [("W", "N"), ("m", "kg"), ("g", "m/s²")],
        "solve": {
            "W": lambda o: o["m"] * o["g"],
            "m": lambda o: o["W"] / o["g"],
            "g": lambda o: o["W"] / o["m"],
        },
        "target": "W",
        "defaults": {"g": "9.81"},
    },
    "Energía cinética  Ek = ½ · m · v²": {
        "params": [("Ek", "J"), ("m", "kg"), ("v", "m/s")],
        "solve": {
            "Ek": lambda o: 0.5 * o["m"] * o["v"] ** 2,
            "m": lambda o: 2 * o["Ek"] / o["v"] ** 2,
            "v": lambda o: (2 * o["Ek"] / o["m"]) ** 0.5,
        },
        "target": "Ek",
    },
    "Densidad  ρ = m / V": {
        "params": [("ρ", "kg/m³"), ("m", "kg"), ("V", "m³")],
        "solve": {
            "ρ": lambda o: o["m"] / o["V"],
            "m": lambda o: o["ρ"] * o["V"],
            "V": lambda o: o["m"] / o["ρ"],
        },
        "target": "ρ",
    },
    "Trabajo  W = F · d": {
        "params": [("W", "J"), ("F", "N"), ("d", "m")],
        "solve": {
            "W": lambda o: o["F"] * o["d"],
            "F": lambda o: o["W"] / o["d"],
            "d": lambda o: o["W"] / o["F"],
        },
        "target": "W",
    },
    "Potencia  P = W / t": {
        "params": [("P", "W"), ("W", "J"), ("t", "s")],
        "solve": {
            "P": lambda o: o["W"] / o["t"],
            "W": lambda o: o["P"] * o["t"],
            "t": lambda o: o["W"] / o["P"],
        },
        "target": "P",
    },
    "Presión  p = F / A": {
        "params": [("p", "Pa"), ("F", "N"), ("A", "m²")],
        "solve": {
            "p": lambda o: o["F"] / o["A"],
            "F": lambda o: o["p"] * o["A"],
            "A": lambda o: o["F"] / o["p"],
        },
        "target": "p",
    },
    "Ley de Ohm  V = I · R": {
        "params": [("V", "V"), ("I", "A"), ("R", "Ω")],
        "solve": {
            "V": lambda o: o["I"] * o["R"],
            "I": lambda o: o["V"] / o["R"],
            "R": lambda o: o["V"] / o["I"],
        },
        "target": "V",
    },
    "Aceleración  a = Δv / Δt": {
        "params": [("a", "m/s²"), ("Δv", "m/s"), ("Δt", "s")],
        "solve": {
            "a": lambda o: o["Δv"] / o["Δt"],
            "Δv": lambda o: o["a"] * o["Δt"],
            "Δt": lambda o: o["Δv"] / o["a"],
        },
        "target": "a",
    },
    "Energía potencial  Ep = m · g · h": {
        "params": [("Ep", "J"), ("m", "kg"), ("g", "m/s²"), ("h", "m")],
        "solve": {
            "Ep": lambda o: o["m"] * o["g"] * o["h"],
            "m": lambda o: o["Ep"] / (o["g"] * o["h"]),
            "g": lambda o: o["Ep"] / (o["m"] * o["h"]),
            "h": lambda o: o["Ep"] / (o["m"] * o["g"]),
        },
        "target": "Ep",
        "defaults": {"g": "9.81"},
    },
    "Ley de Hooke  F = k · x": {
        "params": [("F", "N"), ("k", "N/m"), ("x", "m")],
        "solve": {
            "F": lambda o: o["k"] * o["x"],
            "k": lambda o: o["F"] / o["x"],
            "x": lambda o: o["F"] / o["k"],
        },
        "target": "F",
    },
    "Caudal  Q = V / t": {
        "params": [("Q", "m³/s"), ("V", "m³"), ("t", "s")],
        "solve": {
            "Q": lambda o: o["V"] / o["t"],
            "V": lambda o: o["Q"] * o["t"],
            "t": lambda o: o["V"] / o["Q"],
        },
        "target": "Q",
    },
    "Momento / Impulso  p = m · v": {
        "params": [("p", "kg·m/s"), ("m", "kg"), ("v", "m/s")],
        "solve": {
            "p": lambda o: o["m"] * o["v"],
            "m": lambda o: o["p"] / o["v"],
            "v": lambda o: o["p"] / o["m"],
        },
        "target": "p",
    },
    "Campo gravitatorio  g = G·M / r²": {
        "params": [("g", "m/s²"), ("G", "N·m²/kg²"), ("M", "kg"), ("r", "m")],
        "solve": {
            "g": lambda o: o["G"] * o["M"] / o["r"] ** 2,
            "G": lambda o: o["g"] * o["r"] ** 2 / o["M"],
            "M": lambda o: o["g"] * o["r"] ** 2 / o["G"],
            "r": lambda o: (o["G"] * o["M"] / o["g"]) ** 0.5,
        },
        "target": "g",
        "defaults": {"G": "6.674e-11"},
    },
    "Período de un péndulo  T = 2π√(L/g)": {
        "params": [("T", "s"), ("L", "m"), ("g", "m/s²")],
        "solve": {
            "T": lambda o: 2 * math.pi * (o["L"] / o["g"]) ** 0.5,
            "L": lambda o: o["g"] * (o["T"] / (2 * math.pi)) ** 2,
            "g": lambda o: o["L"] * (2 * math.pi / o["T"]) ** 2,
        },
        "target": "T",
        "defaults": {"g": "9.81"},
    },
    "Frecuencia  f = 1 / T": {
        "params": [("f", "Hz"), ("T", "s")],
        "solve": {
            "f": lambda o: 1.0 / o["T"],
            "T": lambda o: 1.0 / o["f"],
        },
        "target": "f",
    },
    "Energía fotónica  E = h·f": {
        "params": [("E", "J"), ("h", "J·s"), ("f", "Hz")],
        "solve": {
            "E": lambda o: o["h"] * o["f"],
            "h": lambda o: o["E"] / o["f"],
            "f": lambda o: o["E"] / o["h"],
        },
        "target": "E",
        "defaults": {"h": "6.626e-34"},
    },
    "Ley de Coulomb  F = k·q1·q2 / r²": {
        "params": [("F", "N"), ("k", "N·m²/C²"), ("q1", "C"), ("q2", "C"), ("r", "m")],
        "solve": {
            "F": lambda o: o["k"] * o["q1"] * o["q2"] / o["r"] ** 2,
            "k": lambda o: o["F"] * o["r"] ** 2 / (o["q1"] * o["q2"]),
            "q1": lambda o: o["F"] * o["r"] ** 2 / (o["k"] * o["q2"]),
            "q2": lambda o: o["F"] * o["r"] ** 2 / (o["k"] * o["q1"]),
            "r": lambda o: (o["k"] * o["q1"] * o["q2"] / o["F"]) ** 0.5,
        },
        "target": "F",
        "defaults": {"k": "8.9875517923e9"},
    },
    "Potencia eléctrica  P = V · I": {
        "params": [("P", "W"), ("V", "V"), ("I", "A")],
        "solve": {
            "P": lambda o: o["V"] * o["I"],
            "V": lambda o: o["P"] / o["I"],
            "I": lambda o: o["P"] / o["V"],
        },
        "target": "P",
    },
}


class FisicaTab(ttk.Frame):
    def __init__(self, master, tema=None):
        super().__init__(master, padding=16)
        self.tema = tema
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self.formula = tk.StringVar()
        self.calcular = tk.StringVar()
        self.resultado = tk.StringVar(value="")
        self._calc_job = None

        ttk.Label(self, text="Fórmula", style="Sub.TLabel").grid(row=0, column=0, sticky="w")
        cb_formula = ttk.Combobox(self, textvariable=self.formula, state="readonly",
                                  values=list(FORMULAS.keys()), width=40)
        cb_formula.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        cb_formula.bind("<<ComboboxSelected>>", lambda e: self._on_formula())

        self.panel = ttk.Frame(self, style="Card.TFrame", padding=12)
        self.panel.grid(row=2, column=0, sticky="nsew")
        self.panel.columnconfigure(1, weight=1)

        self.entradas = {}

        ttk.Label(self, text="Resultado", style="Sub.TLabel").grid(row=3, column=0, sticky="w", pady=(16, 4))
        self.lbl_resultado = ttk.Label(self, textvariable=self.resultado, style="Resultado.TLabel", anchor="e")
        self.lbl_resultado.grid(row=4, column=0, sticky="ew")

        self.formula.set(list(FORMULAS.keys())[0])
        self._on_formula()
        if self.tema:
            self.tema.registrar(self._aplicar_tema)
            self._aplicar_tema(self.tema)

    def _aplicar_tema(self, tema):
        self.lbl_resultado.configure(background=tema.c("PANEL"))

    def _on_formula(self, *_):
        for w in self.panel.winfo_children():
            w.destroy()
        self.entradas = {}

        datos = FORMULAS[self.formula.get()]
        for fila, (simbolo, unidad) in enumerate(datos["params"]):
            ttk.Label(self.panel, text=simbolo, style="Simbolo.TLabel", width=6).grid(
                row=fila, column=0, sticky="w", padx=(0, 8), pady=3)
            var = tk.StringVar()
            entry = ttk.Entry(self.panel, textvariable=var, font=("Consolas", 12))
            entry.grid(row=fila, column=1, sticky="ew", padx=(0, 8), pady=3)
            entry.bind("<Return>", lambda e: self._calcular())
            var.trace_add("write", self._programar_calculo)
            ttk.Label(self.panel, text=unidad, style="Unidad.TLabel", width=10).grid(
                row=fila, column=2, sticky="w")
            self.entradas[simbolo] = (var, entry)

        n = len(datos["params"])
        ttk.Label(self.panel, text="Calcular", style="CardSub.TLabel").grid(
            row=n, column=0, sticky="w", pady=(14, 4))
        cb = ttk.Combobox(self.panel, textvariable=self.calcular, state="readonly",
                          values=[s for s, _ in datos["params"]], width=8)
        cb.grid(row=n + 1, column=0, sticky="w")
        cb.bind("<<ComboboxSelected>>", lambda e: self._calcular())
        ttk.Button(self.panel, text="Calcular", command=self._calcular).grid(
            row=n + 1, column=1, sticky="w", padx=8)
        self.calcular.set(datos["target"])
        self._restaurar()
        self._calcular()

    def _programar_calculo(self, *_):
        if self._calc_job:
            try:
                self.after_cancel(self._calc_job)
            except Exception:
                pass
        self._calc_job = self.after(80, self._calcular)

    def _restaurar(self):
        datos = FORMULAS[self.formula.get()]
        for simbolo, (var, _entry) in self.entradas.items():
            if simbolo in datos.get("defaults", {}):
                var.set(datos["defaults"][simbolo])

    def _calcular(self, *_):
        self._calc_job = None
        datos = FORMULAS[self.formula.get()]
        target = self.calcular.get()
        valores = {}
        for simbolo, (var, _entry) in self.entradas.items():
            if simbolo == target:
                continue
            try:
                valores[simbolo] = float(var.get().replace(",", "."))
            except ValueError:
                self.resultado.set("Error")
                return
        try:
            r = datos["solve"][target](valores)
        except (ZeroDivisionError, ValueError, TypeError, KeyError, OverflowError):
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
        unidad = dict(datos["params"])[target]
        self.resultado.set(f"{target} = {formato(r)} {unidad}"
                           + sufijo_leible(r))