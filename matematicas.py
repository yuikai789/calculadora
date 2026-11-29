import ast
import math
import os
import re
import sys
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from conversion import formato, sufijo_leible

MAX_EXPR_LEN = 300
MAX_HISTORIAL = 200
MAX_RESULTADO = 1e100

FUNCIONES = {
    "sqrt": math.sqrt, "cbrt": math.cbrt, "abs": abs,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "log": math.log10, "ln": math.log, "exp": math.exp,
    "floor": math.floor, "ceil": math.ceil, "round": round,
    "fact": math.factorial, "rad": math.radians, "deg": math.degrees,
    "min": min, "max": max, "pow": pow,
}
CONSTANTES = {"pi": math.pi, "e": math.e, "tau": math.tau, "phi": (1 + math.sqrt(5)) / 2}


def _coma_como_decimal(expr):
    """Convierte ',' a '.' salvo cuando separa argumentos de una función."""
    out = []
    stack = []
    prev = None
    prev_id = None
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isalpha() or c == "_":
            j = i
            while j < n and (expr[j].isalnum() or expr[j] == "_"):
                j += 1
            out.append(expr[i:j])
            prev, prev_id = "id", expr[i:j]
            i = j
            continue
        if c == "(":
            stack.append(prev == "id" and prev_id in FUNCIONES)
            out.append(c)
            prev, prev_id = "(", None
            i += 1
            continue
        if c == ")":
            if stack:
                stack.pop()
            out.append(c)
            prev = ")"
            i += 1
            continue
        if c == ",":
            out.append("," if stack and stack[-1] else ".")
            prev = None
            i += 1
            continue
        out.append(c)
        prev = None
        prev_id = None
        i += 1
    return "".join(out)


def _multiplicacion_implicita(expr):
    out = []
    prev = None
    prev_id = None
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isdigit():
            j = i
            while j < n and (expr[j].isdigit() or expr[j] == "."):
                j += 1
            if j < n and expr[j] in "eE":
                k = j + 1
                if k < n and expr[k] in "+-":
                    k += 1
                if k < n and expr[k].isdigit():
                    m = k
                    while m < n and (expr[m].isdigit() or expr[m] == "."):
                        m += 1
                    j = m
            if prev in ("num", ")"):
                out.append("*")
            out.append(expr[i:j])
            prev, prev_id = "num", None
            i = j
            continue
        if c == "(":
            es_llamada = prev == "id" and prev_id in FUNCIONES
            if not es_llamada and prev in ("num", ")", "id"):
                out.append("*")
            out.append(c)
            prev, prev_id = "(", None
            i += 1
            continue
        if c == ")":
            out.append(c)
            prev = ")"
            i += 1
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (expr[j].isalnum() or expr[j] == "_"):
                j += 1
            if prev in ("num", ")", "id"):
                out.append("*")
            out.append(expr[i:j])
            prev, prev_id = "id", expr[i:j]
            i = j
            continue
        out.append(c)
        prev = None
        prev_id = None
        i += 1
    return "".join(out)


def _porcentaje(expr):
    patron = re.compile(r"(\d+(?:\.\d+)?)([+-])(\d+(?:\.\d+)?)%")
    previo = None
    while previo != expr:
        previo = expr
        expr = patron.sub(lambda m: f"{m.group(1)}{m.group(2)}({m.group(1)}*{m.group(3)}/100)", expr)
    previo = None
    paren = re.compile(r"(\([^()]+\))\s*%(?!\s*[\dA-Za-z_(.])")
    while previo != expr:
        previo = expr
        expr = paren.sub(r"(\1/100)", expr)
    return re.sub(r"(\d+(?:\.\d+)?)\s*%(?!\s*[\dA-Za-z_(.])", r"(\1/100)", expr)


def _factorial_postfijo(expr):
    patron = re.compile(r"(\d+(?:\.\d+)?|\([^()]+\))!")
    previo = None
    while previo != expr:
        previo = expr
        expr = patron.sub(r"fact(\1)", expr)
    return expr


_NODOS_PERMITIDOS = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Call,
    ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
    ast.Pow, ast.UAdd, ast.USub, ast.BitXor,
)


def _const_num(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        v = _const_num(node.operand)
        return v if isinstance(node.op, ast.UAdd) else -v
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)):
        a = _const_num(node.left)
        b = _const_num(node.right)
        if isinstance(node.op, ast.Add):
            return a + b
        if isinstance(node.op, ast.Sub):
            return a - b
        if isinstance(node.op, ast.Mult):
            return a * b
        if isinstance(node.op, ast.Div):
            return a / b
        if isinstance(node.op, ast.FloorDiv):
            return a // b
        if isinstance(node.op, ast.Mod):
            return a % b
        if isinstance(node.op, ast.Pow):
            if abs(b) > 10000:
                raise ValueError("Exponente demasiado grande")
            return a ** b
    raise TypeError


def _validar(expr):
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, _NODOS_PERMITIDOS):
            raise ValueError("Expresión inválida")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise ValueError("Constante no permitida")
        if isinstance(node, ast.Name):
            if node.id not in FUNCIONES and node.id not in CONSTANTES:
                raise ValueError(f"Símbolo desconocido: {node.id}")
        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Expresión inválida")
            if node.func.id not in FUNCIONES:
                raise ValueError(f"Símbolo desconocido: {node.func.id}")
            if node.func.id == "fact" and node.args:
                try:
                    v = _const_num(node.args[0])
                    if abs(v) > 10000:
                        raise ValueError("Factorial demasiado grande")
                except (TypeError, ZeroDivisionError, OverflowError, ValueError) as e:
                    if isinstance(e, ValueError):
                        raise
            if node.func.id == "pow" and len(node.args) >= 2:
                try:
                    v = _const_num(node.args[1])
                    if abs(v) > 10000:
                        raise ValueError("Exponente demasiado grande")
                except (TypeError, ZeroDivisionError, OverflowError, ValueError) as e:
                    if isinstance(e, ValueError):
                        raise
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            exp = node.right
            try:
                v = _const_num(exp)
                if abs(v) > 10000:
                    raise ValueError("Exponente demasiado grande")
            except (TypeError, ZeroDivisionError, OverflowError, ValueError) as e:
                if isinstance(e, ValueError):
                    raise
            for sub in ast.walk(exp):
                if isinstance(sub, ast.BinOp) and isinstance(sub.op, ast.Pow):
                    raise ValueError("Exponente demasiado grande")
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id in ("fact", "pow"):
                    raise ValueError("Exponente demasiado grande")


def evaluar(expresion):
    expr = expresion.replace("^", "**").replace("×", "*").replace("÷", "/")
    expr = _coma_como_decimal(expr)
    expr = _factorial_postfijo(expr)
    expr = _multiplicacion_implicita(expr)
    expr = _porcentaje(expr)
    expr = re.sub(r"\bmod\b", "%", expr)
    if len(expr) > MAX_EXPR_LEN:
        raise ValueError("Expresión demasiado larga")
    _validar(expr)
    if re.search(r"fact\s*\(\s*[-+]?\d{5,}", expr):
        raise ValueError("Factorial demasiado grande")
    if re.search(r"\*\*\s*\(?\s*[-+]?\d{5,}", expr):
        raise ValueError("Exponente demasiado grande")
    namespace: dict[str, object] = {"__builtins__": {}}
    namespace.update(FUNCIONES)
    namespace.update(CONSTANTES)
    try:
        r = eval(expr, namespace)
    except (OverflowError, MemoryError):
        raise ValueError("Resultado demasiado grande")
    except ZeroDivisionError:
        raise
    try:
        rf = float(r)
    except (TypeError, ValueError, OverflowError):
        return r
    if rf != rf or rf in (float("inf"), float("-inf")) or abs(rf) > MAX_RESULTADO:
        raise ValueError("Resultado no finito")
    return rf


BOTONES = [
    ("(", ")", "%", "C"),
    ("7", "8", "9", "÷"),
    ("4", "5", "6", "×"),
    ("1", "2", "3", "-"),
    ("0", ".", "+/-", "+"),
    ("sqrt", "ln", "log", "^"),
    ("sin", "cos", "tan", "pi"),
    ("e", "fact", "⌫", "="),
    ("Ans", "x²", "1/x", "10^x"),
    ("mod", "!", "abs", "exp"),
]


class MatematicasTab(ttk.Frame):
    def __init__(self, master, tema=None):
        super().__init__(master, padding=8)
        self.tema = tema
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=1)

        self.expresion = tk.StringVar()
        self.resultado = tk.StringVar(value="")
        self.ultimo_valor = ""
        self.ultimo_texto = ""
        self._copiar_timer = None
        self._preview_job = None
        self._btn_font = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self._botones = []
        base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(sys.argv[0]))
        self._archivo_hist = os.path.join(base, "historial_matematicas.txt")
        self._archivo_hist_legacy = os.path.join(os.path.expanduser("~"), ".calculadora_pro_historial.txt")

        self.entry = ttk.Entry(self, textvariable=self.expresion, font=("Consolas", 13))
        self.entry.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        self.entry.bind("<Return>", lambda e: self._evaluar())
        self.entry.bind("<Escape>", lambda e: self._limpiar())
        self.entry.bind("<KeyRelease>", self._preview)
        self.entry.bind("<Control-c>", self._copiar)
        self.entry.focus_set()

        self.lbl_resultado = ttk.Label(self, textvariable=self.resultado, style="Resultado.TLabel", anchor="e")
        self.lbl_resultado.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        self.lbl_resultado.bind("<Double-Button-1>", self._copiar)

        panel = ttk.Frame(self)
        panel.grid(row=2, column=0, sticky="nsew")
        self._panel_botones = panel
        for i, fila in enumerate(BOTONES):
            panel.grid_rowconfigure(i, weight=1)
            for j, texto in enumerate(fila):
                panel.grid_columnconfigure(j, weight=1)
                comando = self._comando(texto)
                btn = tk.Button(panel, text=texto, command=comando, font=self._btn_font,
                                relief="flat", bd=0, highlightthickness=0, padx=2, pady=2,
                                cursor="hand2")
                setattr(btn, "_fulltext", texto)
                btn.grid(row=i, column=j, sticky="nsew", padx=1, pady=1)
                self._botones.append(btn)

        hist_col = ttk.Frame(self)
        hist_col.grid(row=2, column=1, sticky="nsew", padx=(8, 0))
        hist_col.columnconfigure(0, weight=1)
        hist_col.rowconfigure(1, weight=1)
        ttk.Label(hist_col, text="Historial", style="Sub.TLabel").grid(row=0, column=0, sticky="nw")
        self.historial = tk.Listbox(hist_col, font=("Consolas", 9), highlightthickness=0,
                                    relief="flat", borderwidth=0, activestyle="none")
        self.historial.grid(row=1, column=0, sticky="nsew", pady=(4, 0))
        self.historial.bind("<Double-Button-1>", self._usar_historial)

        ctrl = ttk.Frame(hist_col)
        ctrl.grid(row=2, column=0, sticky="ew", pady=(4, 0))
        ttk.Button(ctrl, text="Copiar", style="Sec.TButton", command=self._copiar).pack(side="left", fill="x", expand=True, padx=(0, 3))
        ttk.Button(ctrl, text="Vaciar", style="Sec.TButton", command=self._vaciar_historial).pack(side="left", fill="x", expand=True, padx=(3, 0))

        self.rowconfigure(2, weight=1)
        self._panel_botones.bind("<Configure>", self._ajustar_botones)
        self._cargar_historial()
        self.after_idle(self._ajustar_botones)
        if self.tema:
            self.tema.registrar(self._aplicar_tema)
            self._aplicar_tema(self.tema)

    def _comando(self, texto):
        if texto == "=":
            return self._evaluar
        if texto == "C":
            return self._limpiar
        if texto == "⌫":
            return lambda: self._insertar("", borrar=True)
        if texto == "+/-":
            return self._negativo
        if texto == "Ans":
            return self._usar_ans
        if texto == "x²":
            return lambda: self._insertar("^2")
        if texto == "1/x":
            return lambda: self._insertar("^(-1)")
        if texto == "10^x":
            return lambda: self._insertar("10^(")
        if texto == "mod":
            return lambda: self._insertar(" mod ")
        if texto == "!":
            return self._factorial_sufijo
        if texto == "abs":
            return lambda: self._insertar("abs(")
        if texto == "exp":
            return lambda: self._insertar("exp(")
        return lambda: self._insertar(texto)

    def _insertar(self, texto, borrar=False):
        actual = self.expresion.get()
        if borrar:
            self.expresion.set(actual[:-1])
        else:
            if texto in FUNCIONES:
                self.expresion.set(actual + texto + "(")
            else:
                self.expresion.set(actual + texto)
        self.entry.icursor(tk.END)
        self._preview()
        self.entry.focus_set()

    def _negativo(self):
        expr = self.expresion.get()
        if not expr:
            expr = "-"
        else:
            nums = list(re.finditer(r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", expr))
            if not nums:
                expr = "-" + expr
            else:
                m = nums[-1]
                inicio = m.start()
                precede_menos = inicio > 0 and expr[inicio - 1] == "-"
                if precede_menos:
                    ant = expr[inicio - 2] if inicio >= 2 else ""
                    es_unario = ant == "" or ant in "+-*/%^("
                else:
                    es_unario = False
                if es_unario:
                    expr = expr[:inicio - 1] + expr[inicio:]
                else:
                    expr = expr[:inicio] + "-" + expr[inicio:]
        self.expresion.set(expr)
        self.entry.icursor(tk.END)
        self._preview()
        self.entry.focus_set()

    def _factorial_sufijo(self):
        expr = self.expresion.get()
        if not expr:
            self._insertar("fact(")
            return
        if re.search(r"(fact\([^()]*\)|\d+(?:\.\d+)?)$", expr):
            expr = re.sub(r"(fact\([^()]*\)|\d+(?:\.\d+)?)$", r"fact(\1)", expr)
        else:
            expr += "fact("
        self.expresion.set(expr)
        self.entry.icursor(tk.END)
        self._preview()
        self.entry.focus_set()

    def _limpiar(self):
        self.expresion.set("")
        self.resultado.set("")
        self.entry.focus_set()

    def _evaluar(self):
        expr = self.expresion.get().strip()
        if not expr:
            return
        try:
            r = evaluar(expr)
            texto = f"{expr} = {formato(r)}"
            try:
                float(r)
                self.ultimo_valor = formato(r)
            except (TypeError, ValueError, OverflowError):
                self.ultimo_valor = ""
            self.ultimo_texto = texto + sufijo_leible(r)
            self.resultado.set(self.ultimo_texto)
            self.historial.insert(0, texto)
            self._recortar_historial()
            self._guardar_historial()
            self.expresion.set(formato(r))
        except Exception:
            self.resultado.set("Error")
        self.entry.icursor(tk.END)
        self.entry.focus_set()

    def _preview(self, event=None):
        if event is not None and getattr(event, "keysym", "") in ("Return", "Escape"):
            return
        if self._preview_job:
            try:
                self.after_cancel(self._preview_job)
            except Exception:
                pass
        self._preview_job = self.after(80, self._ejecutar_preview)

    def _ejecutar_preview(self):
        self._preview_job = None
        expr = self.expresion.get().strip()
        if not expr:
            return
        try:
            r = evaluar(expr)
            self.resultado.set(f"{expr} = {formato(r)}" + sufijo_leible(r))
        except Exception:
            pass

    def _copiar(self, *_):
        if not self.ultimo_valor:
            return
        self.clipboard_clear()
        self.clipboard_append(self.ultimo_valor)
        self.resultado.set(self.ultimo_texto + "   [copiado]")
        if self._copiar_timer is not None:
            try:
                self.after_cancel(self._copiar_timer)
            except Exception:
                pass
        self._copiar_timer = self.after(1600, self._restaurar_resultado)

    def _restaurar_resultado(self):
        self._copiar_timer = None
        self.resultado.set(self.ultimo_texto)

    def _usar_ans(self):
        if not self.ultimo_valor:
            return
        if self.expresion.get() != self.ultimo_valor:
            self._insertar(self.ultimo_valor)
        self.entry.focus_set()

    def _recortar_historial(self):
        exceso = self.historial.size() - MAX_HISTORIAL
        if exceso > 0:
            self.historial.delete(self.historial.size() - exceso, "end")

    def _cargar_historial(self):
        rutas = [self._archivo_hist]
        if not os.path.exists(self._archivo_hist) and os.path.exists(self._archivo_hist_legacy):
            rutas.append(self._archivo_hist_legacy)
        lineas = []
        for ruta in rutas:
            try:
                with open(ruta, encoding="utf-8") as f:
                    lineas.extend(linea.rstrip("\n") for linea in f if linea.strip())
            except OSError:
                continue
        for linea in lineas[-MAX_HISTORIAL:]:
            self.historial.insert("end", linea)
        if lineas and not os.path.exists(self._archivo_hist):
            self._guardar_historial()

    def _guardar_historial(self):
        try:
            with open(self._archivo_hist, "w", encoding="utf-8") as f:
                for linea in self.historial.get(0, "end"):
                    f.write(linea + "\n")
        except OSError:
            pass

    def _aplicar_tema(self, tema):
        c = tema.c
        for btn in self._botones:
            btn.configure(bg=c("ACCENTO"), fg=c("SEL_FG"), activebackground=c("HOVER"),
                          activeforeground=c("SEL_FG"))
        self.historial.configure(bg=c("ENTRADA"), fg=c("TEXTO"),
                                 selectbackground=c("ACCENTO"), selectforeground=c("SEL_FG"))

    def _ajustar_botones(self, event=None):
        if not self._botones:
            return
        ancho = self._panel_botones.winfo_width()
        if ancho <= 1:
            return
        cols = max(len(f) for f in BOTONES)
        ancho_btn = max(30, (ancho // cols) - 4)
        size = 10
        if ancho_btn < 72:
            size = 9
        if ancho_btn < 60:
            size = 8
        if ancho_btn < 50:
            size = 7
        self._btn_font.configure(size=size)
        for btn in self._botones:
            txt = getattr(btn, "_fulltext", btn.cget("text"))
            if self._btn_font.measure(txt) > ancho_btn - 8 and len(txt) > 4:
                btn.configure(text=txt[: max(1, len(txt) - 2)] + "…")
                while self._btn_font.measure(btn.cget("text")) > ancho_btn - 8 and len(btn.cget("text")) > 2:
                    cur = btn.cget("text")
                    btn.configure(text=cur[:-2] + "…")
            else:
                btn.configure(text=txt)

    def _vaciar_historial(self):
        self.historial.delete(0, "end")
        self._guardar_historial()

    def _usar_historial(self, *_):
        sel = self.historial.curselection()
        if not sel:
            return
        item = self.historial.get(sel[0])
        self.expresion.set(item.split(" = ")[-1])
        self.entry.icursor(tk.END)
        self._preview()
        self.entry.focus_set()
