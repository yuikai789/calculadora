import tkinter as tk
from tkinter import ttk
from conversion import CATEGORIAS, formato, sufijo_leible

TIEMPO = CATEGORIAS["Tiempo"]["units"]
DATOS = CATEGORIAS["Datos"]["units"]

VELOCIDAD = {
    "B/s": 1.0,
    "KB/s": 1024.0,
    "MB/s": 1024.0 ** 2,
    "GB/s": 1024.0 ** 3,
    "b/s": 0.125,
    "kb/s": 1024.0 / 8.0,
    "Mb/s": (1024.0 ** 2) / 8.0,
    "Gb/s": (1024.0 ** 3) / 8.0,
}

UNIDADES_RESULTADO = list(TIEMPO.keys())


def desglose(segundos):
    try:
        seg = float(segundos)
    except (TypeError, ValueError, OverflowError):
        return "Error"
    if seg != seg or seg in (float("inf"), float("-inf")):
        return "Error"
    signo = "-" if seg < 0 else ""
    seg = abs(seg)
    if seg < 60:
        return f"{signo}{formato(seg)} s"
    s = int(round(seg))
    dias, s = divmod(s, 86400)
    horas, s = divmod(s, 3600)
    minu, s = divmod(s, 60)
    partes = []
    if dias:
        partes.append(f"{dias} d")
    if horas:
        partes.append(f"{horas} h")
    if minu:
        partes.append(f"{minu} min")
    if s or not partes:
        partes.append(f"{s} s")
    return signo + " ".join(partes)


class TiempoTab(ttk.Frame):
    def __init__(self, master, tema=None):
        super().__init__(master, padding=0)
        self.tema = tema
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self._canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self._inner = ttk.Frame(self._canvas, padding=16)
        self._inner.columnconfigure(0, weight=1)
        self._win = self._canvas.create_window((0, 0), window=self._inner, anchor="nw")
        self._canvas.configure(yscrollcommand=scroll.set)
        self._canvas.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        self._inner.bind("<Configure>", lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all")))
        self._canvas.bind("<Configure>", lambda e: self._canvas.itemconfigure(self._win, width=e.width))
        self._canvas.bind("<Enter>", self._bind_mousewheel)
        self._canvas.bind("<Leave>", self._unbind_mousewheel)

        self._build_tareas()
        self._build_descarga()
        if self.tema:
            self.tema.registrar(self._aplicar_tema)
            self._aplicar_tema(self.tema)

    def _bind_mousewheel(self, _=None):
        self._canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _=None):
        self._canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        if self._canvas.winfo_exists():
            self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _aplicar_tema(self, tema):
        c = tema.c
        self._canvas.configure(bg=c("BG"))
        if hasattr(self, "lista"):
            self.lista.configure(bg=c("ENTRADA"), fg=c("TEXTO"),
                                 selectbackground=c("ACCENTO"), selectforeground=c("SEL_FG"))

    # ---------- Tareas ----------
    def _build_tareas(self):
        ttk.Label(self._inner, text="Tiempo de tareas", style="Resultado.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 4))

        top = ttk.Frame(self._inner)
        top.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        top.columnconfigure(1, weight=1)

        ttk.Label(top, text="Cantidad", style="Sub.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(top, text="Duración por tarea", style="Sub.TLabel").grid(row=0, column=2, sticky="w")
        self.cantidad = tk.StringVar()
        self.duracion = tk.StringVar()
        self.unidad_tarea = tk.StringVar(value="min")
        e_cant = ttk.Entry(top, textvariable=self.cantidad, font=("Consolas", 11), width=10)
        e_cant.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        e_dur = ttk.Entry(top, textvariable=self.duracion, font=("Consolas", 11))
        e_dur.grid(row=1, column=1, sticky="ew", padx=(0, 8))
        cb = ttk.Combobox(top, textvariable=self.unidad_tarea, state="readonly",
                          values=UNIDADES_RESULTADO, width=8)
        cb.grid(row=1, column=2, padx=(0, 8))
        btn = ttk.Button(top, text="+ Agregar", command=self._agregar_tarea)
        btn.grid(row=1, column=3, sticky="ew")

        e_cant.bind("<Return>", lambda e: self._agregar_tarea())
        e_dur.bind("<Return>", lambda e: self._agregar_tarea())

        self.e_cant = e_cant
        self.e_dur = e_dur

        self.lista = tk.Listbox(self._inner, height=4, relief="flat", highlightthickness=0,
                                borderwidth=0, activestyle="none")
        self.lista.grid(row=2, column=0, sticky="ew")

        fila2 = ttk.Frame(self._inner)
        fila2.grid(row=3, column=0, sticky="ew", pady=(6, 0))
        ttk.Button(fila2, text="Quitar seleccionada", command=self._quitar_tarea).pack(side="left")
        ttk.Button(fila2, text="Vaciar", command=self._vaciar_tareas).pack(side="left", padx=6)
        ttk.Label(fila2, text="Tareas totales:", style="Sub.TLabel").pack(side="left", padx=(16, 4))
        self.total_tareas = tk.StringVar(value="0")
        ttk.Label(fila2, textvariable=self.total_tareas, style="Sub.TLabel").pack(side="left")

        fila3 = ttk.Frame(self._inner)
        fila3.grid(row=4, column=0, sticky="ew", pady=(14, 4))
        ttk.Label(fila3, text="Resultado en:", style="Sub.TLabel").pack(side="left")
        self.resultado_unidad_t = tk.StringVar(value="min")
        ttk.Combobox(fila3, textvariable=self.resultado_unidad_t, state="readonly",
                     values=UNIDADES_RESULTADO, width=8).pack(side="left", padx=(8, 8))
        self.resultado_tareas = tk.StringVar(value="0 min")
        ttk.Label(fila3, textvariable=self.resultado_tareas, style="Resultado.TLabel").pack(side="left")

        self.tareas = []

    def _filas(self, n):
        max_h = 8
        return max(1, min(n, max_h))

    def _agregar_tarea(self, *_):
        try:
            cant = float(self.cantidad.get().replace(",", "."))
            dur = float(self.duracion.get().replace(",", "."))
        except ValueError:
            return
        if cant < 0 or dur < 0:
            return
        unidad = self.unidad_tarea.get()
        if unidad not in TIEMPO:
            self.resultado_tareas.set("Error")
            return
        self.tareas.append((cant, dur, unidad))
        self._refrescar_lista()
        self.e_dur.focus_set()
        self._calcular_tareas()

    def _quitar_tarea(self):
        sel = self.lista.curselection()
        if sel:
            self.tareas.pop(sel[0])
            self._refrescar_lista()
            self._calcular_tareas()

    def _vaciar_tareas(self):
        self.tareas.clear()
        self._refrescar_lista()
        self._calcular_tareas()

    def _refrescar_lista(self):
        self.lista.delete(0, "end")
        total = 0
        for cant, dur, unidad in self.tareas:
            self.lista.insert("end", f"{formato(cant)} tareas × {formato(dur)} {unidad}")
            total += cant
        self.total_tareas.set(str(int(total)) if total == int(total) else formato(total))

    def _calcular_tareas(self, *_):
        try:
            total_s = sum(cant * dur * TIEMPO[unidad] for cant, dur, unidad in self.tareas)
            unidad = self.resultado_unidad_t.get()
            if unidad not in TIEMPO:
                self.resultado_tareas.set("Error")
                return
            valor = total_s / TIEMPO[unidad]
        except (ValueError, KeyError, OverflowError, ZeroDivisionError, TypeError):
            self.resultado_tareas.set("Error")
            return
        self.resultado_tareas.set(f"{formato(valor)} {unidad}   ·   {desglose(total_s)}"
                                  + sufijo_leible(valor))

    # ---------- Descarga ----------
    def _build_descarga(self):
        sep = ttk.Separator(self._inner, orient="horizontal")
        sep.grid(row=5, column=0, sticky="ew", pady=(18, 14))

        ttk.Label(self._inner, text="Tiempo de descarga", style="Resultado.TLabel").grid(
            row=6, column=0, sticky="w", pady=(0, 8))

        gfila1 = ttk.Frame(self._inner)
        gfila1.grid(row=7, column=0, sticky="ew", pady=(0, 8))
        gfila1.columnconfigure(1, weight=1)
        ttk.Label(gfila1, text="Tamaño del archivo", style="Sub.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(gfila1, text="Velocidad", style="Sub.TLabel").grid(row=0, column=3, sticky="w")
        self.tamano = tk.StringVar()
        self.tamano_unidad = tk.StringVar(value="GB")
        self.velocidad = tk.StringVar()
        self.velocidad_unidad = tk.StringVar(value="MB/s")
        ttk.Entry(gfila1, textvariable=self.tamano, font=("Consolas", 12)).grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=(0, 8))
        ttk.Combobox(gfila1, textvariable=self.tamano_unidad, state="readonly",
                     values=list(DATOS.keys()), width=6).grid(row=1, column=2, sticky="w", padx=(0, 16))
        ttk.Entry(gfila1, textvariable=self.velocidad, font=("Consolas", 12)).grid(
            row=1, column=3, columnspan=2, sticky="ew", padx=(0, 8))
        ttk.Combobox(gfila1, textvariable=self.velocidad_unidad, state="readonly",
                     values=list(VELOCIDAD.keys()), width=7).grid(row=1, column=5, sticky="w")

        gfila2 = ttk.Frame(self._inner)
        gfila2.grid(row=9, column=0, sticky="w", pady=(6, 0))
        ttk.Label(gfila2, text="Resultado en:", style="Sub.TLabel").pack(side="left")
        self.resultado_unidad_d = tk.StringVar(value="auto")
        ttk.Combobox(gfila2, textvariable=self.resultado_unidad_d, state="readonly",
                     values=["auto"] + UNIDADES_RESULTADO, width=6).pack(side="left", padx=(8, 8))
        self.resultado_descarga = tk.StringVar(value="—")
        ttk.Label(gfila2, textvariable=self.resultado_descarga, style="Resultado.TLabel").pack(side="left")

        self.tamano.trace_add("write", self._calcular_descarga)
        self.velocidad.trace_add("write", self._calcular_descarga)
        self.tamano_unidad.trace_add("write", self._calcular_descarga)
        self.velocidad_unidad.trace_add("write", self._calcular_descarga)
        self.resultado_unidad_d.trace_add("write", self._calcular_descarga)
        gfila1.bind("<Return>", lambda e: self._calcular_descarga())

        ttk.Separator(self._inner, orient="horizontal").grid(row=10, column=0, sticky="ew", pady=(18, 14))
        ttk.Label(self._inner, text="Suma / diferencia de duraciones", style="Resultado.TLabel").grid(
            row=11, column=0, sticky="w", pady=(0, 8))
        fila_d = ttk.Frame(self._inner)
        fila_d.grid(row=12, column=0, sticky="ew")
        fila_d.columnconfigure(1, weight=1)
        fila_d.columnconfigure(3, weight=1)
        self.dur_a = tk.StringVar()
        self.dur_a_u = tk.StringVar(value="min")
        self.dur_b = tk.StringVar()
        self.dur_b_u = tk.StringVar(value="s")
        self.dur_op = tk.StringVar(value="+")
        self.dur_res_u = tk.StringVar(value="auto")
        self.resultado_dur = tk.StringVar(value="—")
        ttk.Entry(fila_d, textvariable=self.dur_a, font=("Consolas", 11)).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Combobox(fila_d, textvariable=self.dur_a_u, state="readonly", values=UNIDADES_RESULTADO, width=7).grid(row=0, column=1, sticky="w", padx=(0, 8))
        ttk.Combobox(fila_d, textvariable=self.dur_op, state="readonly", values=["+", "-"], width=3).grid(row=0, column=2, padx=(0, 8))
        ttk.Entry(fila_d, textvariable=self.dur_b, font=("Consolas", 11)).grid(row=0, column=3, sticky="ew", padx=(0, 6))
        ttk.Combobox(fila_d, textvariable=self.dur_b_u, state="readonly", values=UNIDADES_RESULTADO, width=7).grid(row=0, column=4, sticky="w", padx=(0, 8))
        ttk.Combobox(fila_d, textvariable=self.dur_res_u, state="readonly", values=["auto"] + UNIDADES_RESULTADO, width=7).grid(row=0, column=5, sticky="w")
        ttk.Label(self._inner, textvariable=self.resultado_dur, style="Resultado.TLabel").grid(row=13, column=0, sticky="w", pady=(8, 0))
        for v in (self.dur_a, self.dur_a_u, self.dur_b, self.dur_b_u, self.dur_op, self.dur_res_u):
            v.trace_add("write", self._calcular_duracion)

    def _calcular_descarga(self, *_):
        try:
            tam = float(self.tamano.get().replace(",", ".")) * DATOS[self.tamano_unidad.get()]
            vel = float(self.velocidad.get().replace(",", ".")) * VELOCIDAD[self.velocidad_unidad.get()]
            seg = tam / vel
        except (ValueError, ZeroDivisionError, KeyError, OverflowError, TypeError):
            self.resultado_descarga.set("—" if not self.tamano.get().strip() or not self.velocidad.get().strip() else "Error")
            return
        if seg != seg or seg in (float("inf"), float("-inf")) or seg < 0:
            self.resultado_descarga.set("Error")
            return
        u = self.resultado_unidad_d.get()
        if u == "auto":
            self.resultado_descarga.set(desglose(seg))
        elif u in TIEMPO:
            self.resultado_descarga.set(f"{formato(seg / TIEMPO[u])} {u}   ·   {desglose(seg)}"
                                        + sufijo_leible(seg / TIEMPO[u]))
        else:
            self.resultado_descarga.set("Error")

    def _calcular_duracion(self, *_):
        try:
            a = float(self.dur_a.get().replace(",", ".")) * TIEMPO[self.dur_a_u.get()]
            b = float(self.dur_b.get().replace(",", ".")) * TIEMPO[self.dur_b_u.get()]
            seg = a + b if self.dur_op.get() == "+" else a - b
        except (ValueError, KeyError, OverflowError, TypeError):
            self.resultado_dur.set("—" if not self.dur_a.get().strip() or not self.dur_b.get().strip() else "Error")
            return
        if seg != seg or seg in (float("inf"), float("-inf")):
            self.resultado_dur.set("Error")
            return
        u = self.dur_res_u.get()
        if u == "auto":
            self.resultado_dur.set(desglose(seg))
        elif u in TIEMPO:
            self.resultado_dur.set(f"{formato(seg / TIEMPO[u])} {u}   ·   {desglose(seg)}")
        else:
            self.resultado_dur.set("Error")
