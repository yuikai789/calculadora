import math
import tkinter as tk
from tkinter import ttk

CATEGORIAS = {
    "Longitud": {
        "base": "m",
        "units": {
            "mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
            "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344, "mn": 1852.0,
        },
    },
    "Masa": {
        "base": "kg",
        "units": {
            "mg": 1e-6, "g": 0.001, "kg": 1.0, "t": 1000.0,
            "oz": 0.028349523125, "lb": 0.45359237, "stone": 6.35029318,
        },
    },
    "Temperatura": {"especial": True},
    "Tiempo": {
        "base": "s",
        "units": {
            "ms": 0.001, "s": 1.0, "min": 60.0, "h": 3600.0,
            "día": 86400.0, "semana": 604800.0, "año": 31557600.0,
        },
    },
    "Velocidad": {
        "base": "m/s",
        "units": {
            "m/s": 1.0, "km/h": 1.0 / 3.6, "mph": 0.44704,
            "kn": 0.514444444, "ft/s": 0.3048,
        },
    },
    "Área": {
        "base": "m²",
        "units": {
            "mm²": 1e-6, "cm²": 1e-4, "m²": 1.0, "ha": 10000.0, "km²": 1e6,
            "in²": 0.00064516, "ft²": 0.09290304, "acre": 4046.8564224,
        },
    },
    "Volumen": {
        "base": "m³",
        "units": {
            "ml": 1e-6, "l": 0.001, "m³": 1.0, "cm³": 1e-6,
            "gal US": 0.003785411784, "qt US": 0.000946352946, "cup US": 0.0002365882365,
            "fl oz US": 0.00002957352956, "in³": 0.000016387064, "ft³": 0.028316846592,
        },
    },
    "Presión": {
        "base": "Pa",
        "units": {
            "Pa": 1.0, "kPa": 1000.0, "MPa": 1e6, "bar": 100000.0,
            "atm": 101325.0, "mmHg": 133.3223684, "psi": 6894.757293,
        },
    },
    "Energía": {
        "base": "J",
        "units": {
            "J": 1.0, "kJ": 1000.0, "cal": 4.184, "kcal": 4184.0,
            "Wh": 3600.0, "kWh": 3.6e6, "BTU": 1055.05585, "eV": 1.602176634e-19,
        },
    },
    "Potencia": {
        "base": "W",
        "units": {
            "W": 1.0, "kW": 1000.0, "MW": 1e6, "hp": 745.6998715822702, "cv": 735.49875,
        },
    },
    "Datos": {
        "base": "B",
        "units": {
            "bit": 0.125, "B": 1.0, "KB": 1024.0, "MB": 1024.0 ** 2,
            "GB": 1024.0 ** 3, "TB": 1024.0 ** 4, "PB": 1024.0 ** 5,
        },
    },
    "Ángulo": {
        "base": "rad",
        "units": {
            "rad": 1.0, "deg": math.pi / 180.0, "grad": math.pi / 200.0,
            "arcmin": math.pi / 10800.0, "arcsec": math.pi / 648000.0, "vuelta": 2.0 * math.pi,
        },
    },
    "Frecuencia": {
        "base": "Hz",
        "units": {
            "Hz": 1.0, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9, "rpm": 1.0 / 60.0,
        },
    },
    "Fuerza": {
        "base": "N",
        "units": {
            "N": 1.0, "kN": 1000.0, "dyn": 1e-5, "lbf": 4.4482216152605, "kgf": 9.80665,
        },
    },
}

UNIDADES_TEMP = ("°C", "°F", "K")


def _a_celsius(valor, unidad):
    if unidad == "°C":
        return valor
    if unidad == "°F":
        return (valor - 32.0) * 5.0 / 9.0
    if unidad == "K":
        return valor - 273.15
    raise ValueError(unidad)


def _de_celsius(valor, unidad):
    if unidad == "°C":
        return valor
    if unidad == "°F":
        return valor * 9.0 / 5.0 + 32.0
    if unidad == "K":
        return valor + 273.15
    raise ValueError(unidad)


def convertir(valor, categoria, de, a):
    if categoria == "Temperatura":
        return _de_celsius(_a_celsius(valor, de), a)
    datos = CATEGORIAS[categoria]
    return valor * datos["units"][de] / datos["units"][a]


def formato(v):
    if isinstance(v, complex):
        return "Error"
    try:
        f = float(v)
    except (TypeError, ValueError, OverflowError):
        return str(v)
    if f != f or f in (float("inf"), float("-inf")):
        return "Error"
    if f == 0:
        return "0"
    if abs(f) >= 1e12 or (abs(f) < 1e-6 and f != 0):
        return f"{f:.6e}"
    return f"{f:.6g}"


def _mantisa(x):
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    s = f"{x:.4g}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def formato_leible(v):
    if isinstance(v, complex):
        return ""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return ""
    if f != f or f in (float("inf"), float("-inf")):
        return ""
    if f == 0:
        return "0"
    signo = "-" if f < 0 else ""
    a = abs(f)
    r = float(f"{a:.3g}")
    niveles = (
        (1e24, "cuatrillones", "cuatrillón"),
        (1e21, "mil trillones", None),
        (1e18, "trillones", "trillón"),
        (1e15, "mil billones", None),
        (1e12, "billones", "billón"),
        (1e9, "mil millones", None),
        (1e6, "millones", "millón"),
        (1e3, "mil", None),
    )
    for umbral, plural, singular in niveles:
        if r >= umbral:
            valor = r / umbral
            mant = _mantisa(valor)
            if singular is not None and valor == 1:
                return f"{signo}{mant} {singular}"
            return f"{signo}{mant} {plural}"
    return f"{signo}{formato(a)}"


def sufijo_leible(v):
    leg = formato_leible(v)
    if not leg:
        return ""
    try:
        f = float(v)
    except (TypeError, ValueError, OverflowError):
        return ""
    if leg == formato(f):
        return ""
    return f"  ·  {leg}"


class ConversionTab(ttk.Frame):
    def __init__(self, master, tema=None):
        super().__init__(master, padding=16)
        self.tema = tema

        self.valor = tk.StringVar(value="1")
        self.categoria = tk.StringVar()
        self.de = tk.StringVar()
        self.a = tk.StringVar()
        self.resultado = tk.StringVar(value="0")
        self._ultimo_resultado = ""
        self._calc_job = None

        ttk.Label(self, text="Categoría", style="Sub.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 6))
        cb_cat = ttk.Combobox(self, textvariable=self.categoria, state="readonly",
                              values=list(CATEGORIAS.keys()), width=24)
        cb_cat.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 14))

        card = ttk.Frame(self, style="Card.TFrame", padding=14)
        card.grid(row=2, column=0, columnspan=2, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=0)

        ttk.Label(card, text="De", style="CardSub.TLabel").grid(row=0, column=0, sticky="w")
        self.entry = ttk.Entry(card, textvariable=self.valor, font=("Consolas", 14))
        self.entry.grid(row=1, column=0, sticky="ew", pady=(2, 10))
        self.cb_de = ttk.Combobox(card, textvariable=self.de, state="readonly", width=12)
        self.cb_de.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(2, 10))

        acciones = ttk.Frame(card, style="Card.TFrame")
        acciones.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        ttk.Button(acciones, text="⇅ Intercambiar", style="Sec.TButton", command=self._swap).pack(side="left")
        ttk.Button(acciones, text="Copiar resultado", style="Sec.TButton", command=self._copiar).pack(side="left", padx=8)

        ttk.Label(card, text="A", style="CardSub.TLabel").grid(row=3, column=0, sticky="w")
        self.cb_a = ttk.Combobox(card, textvariable=self.a, state="readonly", width=12)
        self.cb_a.grid(row=4, column=1, sticky="ew", padx=(10, 0))

        ttk.Label(card, text="Resultado", style="CardSub.TLabel").grid(row=5, column=0, sticky="w", pady=(14, 2))
        self.lbl_resultado = ttk.Label(card, textvariable=self.resultado, style="Resultado.TLabel", anchor="e")
        self.lbl_resultado.grid(row=6, column=0, columnspan=2, sticky="ew")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self.categoria.set("Longitud")
        self._on_categoria()

        self.valor.trace_add("write", self._programar_calculo)
        self.categoria.trace_add("write", self._on_categoria)
        self.de.trace_add("write", self._programar_calculo)
        self.a.trace_add("write", self._programar_calculo)
        self.entry.bind("<Return>", lambda e: self._calcular())
        if self.tema:
            self.tema.registrar(self._aplicar_tema)
            self._aplicar_tema(self.tema)

    def _on_categoria(self, *_):
        cat = self.categoria.get()
        if cat == "Temperatura":
            unidades = list(UNIDADES_TEMP)
        else:
            unidades = list(CATEGORIAS[cat]["units"].keys())
        self.cb_de["values"] = unidades
        self.cb_a["values"] = unidades
        self.de.set(unidades[0])
        self.a.set(unidades[1] if len(unidades) > 1 else unidades[0])
        self._calcular()

    def _aplicar_tema(self, tema):
        self.lbl_resultado.configure(background=tema.c("PANEL"))

    def _programar_calculo(self, *_):
        if self._calc_job:
            try:
                self.after_cancel(self._calc_job)
            except Exception:
                pass
        self._calc_job = self.after(60, self._calcular)

    def _swap(self):
        de, a = self.de.get(), self.a.get()
        self.de.set(a)
        self.a.set(de)

    def _copiar(self, *_):
        txt = self._ultimo_resultado or self.resultado.get().strip()
        if not txt or txt == "Error":
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(txt)
            self.resultado.set(txt + "   [copiado]")
            self.after(1200, lambda: self.resultado.set(txt))
        except Exception:
            pass

    def _calcular(self, *_):
        self._calc_job = None
        try:
            v = float(self.valor.get().replace(",", "."))
            r = convertir(v, self.categoria.get(), self.de.get(), self.a.get())
            msg = f"{formato(r)} {self.a.get()}"
            msg += sufijo_leible(r)
            self._ultimo_resultado = msg
            self.resultado.set(msg)
        except (ValueError, ZeroDivisionError, KeyError, OverflowError):
            self.resultado.set("Error")
