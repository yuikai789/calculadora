"""Tema centralizado con soporte de personalización."""

from __future__ import annotations

import json
import os
import sys
import tkinter as tk
from tkinter import ttk

PALETAS = {
    "Oscuro": {
        "BG": "#0f1117",
        "PANEL": "#1a1e29",
        "ENTRADA": "#222736",
        "ENTRADA_FOCUS": "#262c3d",
        "TEXTO": "#eceef4",
        "SUB": "#9aa3b5",
        "POSITIVO": "#34d399",
        "NEGATIVO": "#f87171",
        "BORDE": "#2b3246",
        "SEL_FG": "#ffffff",
    },
    "Claro": {
        "BG": "#f4f6fb",
        "PANEL": "#ffffff",
        "ENTRADA": "#eef1f7",
        "ENTRADA_FOCUS": "#e4e9f3",
        "TEXTO": "#1b2230",
        "SUB": "#5d6b82",
        "POSITIVO": "#059669",
        "NEGATIVO": "#dc2626",
        "BORDE": "#d7deea",
        "SEL_FG": "#ffffff",
    },
}

ACENTOS = {
    "Violeta": {"ACCENTO": "#8b5cf6", "ACCENTO2": "#22d3ee", "HOVER": "#9d71fa", "PRESSED": "#6d3fe0"},
    "Azul": {"ACCENTO": "#3b82f6", "ACCENTO2": "#06b6d4", "HOVER": "#60a5fa", "PRESSED": "#2563eb"},
    "Verde": {"ACCENTO": "#10b981", "ACCENTO2": "#22d3ee", "HOVER": "#34d399", "PRESSED": "#059669"},
    "Rosa": {"ACCENTO": "#ec4899", "ACCENTO2": "#f59e0b", "HOVER": "#f472b6", "PRESSED": "#db2777"},
    "Naranja": {"ACCENTO": "#f97316", "ACCENTO2": "#facc15", "HOVER": "#fb923c", "PRESSED": "#ea580c"},
}

DEFAULT_CONFIG = {"modo": "Oscuro", "acento": "Violeta"}


def _base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(sys.argv[0]))


def config_path():
    return os.path.join(_base_dir(), "config_calculadora.json")


def cargar_config():
    cfg = dict(DEFAULT_CONFIG)
    try:
        with open(config_path(), encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            if data.get("modo") in PALETAS:
                cfg["modo"] = data["modo"]
            if data.get("acento") in ACENTOS:
                cfg["acento"] = data["acento"]
    except Exception:
        pass
    return cfg


def guardar_config(cfg):
    try:
        with open(config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


class Tema:
    def __init__(self):
        cfg = cargar_config()
        self.modo = cfg["modo"]
        self.acento = cfg["acento"]
        self.callbacks = []
        self._resolver()

    def _resolver(self):
        p = PALETAS[self.modo]
        a = ACENTOS[self.acento]
        self.colores = {**p, **a}

    def c(self, nombre):
        return self.colores[nombre]

    def actualizar(self, modo=None, acento=None):
        if modo in PALETAS:
            self.modo = modo
        if acento in ACENTOS:
            self.acento = acento
        self._resolver()
        guardar_config({"modo": self.modo, "acento": self.acento})
        for cb in list(self.callbacks):
            try:
                cb(self)
            except Exception:
                pass

    def registrar(self, cb):
        if cb not in self.callbacks:
            self.callbacks.append(cb)

    def aplicar(self, root):
        c = self.c
        style = ttk.Style(root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        root.configure(bg=c("BG"))
        style.configure(".", background=c("BG"), foreground=c("TEXTO"))
        style.configure("TFrame", background=c("BG"))
        style.configure("Card.TFrame", background=c("PANEL"))
        style.configure("TLabel", background=c("BG"), foreground=c("TEXTO"), font=("Segoe UI", 10))
        style.configure("Sub.TLabel", background=c("BG"), foreground=c("SUB"), font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=c("PANEL"), foreground=c("TEXTO"), font=("Segoe UI", 10))
        style.configure("CardSub.TLabel", background=c("PANEL"), foreground=c("SUB"), font=("Segoe UI", 9))
        style.configure("Simbolo.TLabel", background=c("PANEL"), foreground=c("ACCENTO2"), font=("Segoe UI", 12, "bold"))
        style.configure("Unidad.TLabel", background=c("PANEL"), foreground=c("SUB"), font=("Segoe UI", 10))
        style.configure("Resultado.TLabel", background=c("PANEL"), foreground=c("POSITIVO"), font=("Consolas", 16, "bold"))
        style.configure("Header.TLabel", background=c("BG"), foreground=c("TEXTO"), font=("Segoe UI", 20, "bold"))

        style.configure("TEntry", fieldbackground=c("ENTRADA"), foreground=c("TEXTO"),
                        insertcolor=c("TEXTO"), bordercolor=c("BORDE"), lightcolor=c("BORDE"),
                        darkcolor=c("BORDE"), relief="flat", padding=(8, 7))
        style.map("TEntry", fieldbackground=[("focus", c("ENTRADA_FOCUS"))],
                  bordercolor=[("focus", c("ACCENTO"))], lightcolor=[("focus", c("ACCENTO"))],
                  darkcolor=[("focus", c("ACCENTO"))])

        style.configure("TCombobox", fieldbackground=c("ENTRADA"), background=c("ENTRADA"),
                        foreground=c("TEXTO"), arrowcolor=c("ACCENTO2"), bordercolor=c("BORDE"),
                        lightcolor=c("BORDE"), darkcolor=c("BORDE"),
                        readonlybackground=c("ENTRADA"), selectbackground=c("ENTRADA_FOCUS"),
                        padding=(8, 7), relief="flat")
        style.map("TCombobox", fieldbackground=[("readonly", c("ENTRADA"))],
                  foreground=[("readonly", c("TEXTO"))],
                  bordercolor=[("focus", c("ACCENTO")), ("readonly", c("BORDE"))],
                  lightcolor=[("focus", c("ACCENTO"))], darkcolor=[("focus", c("ACCENTO"))])

        root.option_add("*TCombobox*Listbox.background", c("ENTRADA"))
        root.option_add("*TCombobox*Listbox.foreground", c("TEXTO"))
        root.option_add("*TCombobox*Listbox.selectBackground", c("ACCENTO"))
        root.option_add("*TCombobox*Listbox.selectForeground", c("SEL_FG"))
        root.option_add("*Listbox.background", c("ENTRADA"))
        root.option_add("*Listbox.foreground", c("TEXTO"))
        root.option_add("*Listbox.selectBackground", c("ACCENTO"))
        root.option_add("*Listbox.selectForeground", c("SEL_FG"))
        root.option_add("*Listbox.relief", "flat")
        root.option_add("*Listbox.borderWidth", 0)

        style.configure("TNotebook", background=c("BG"), borderwidth=0, tabmargins=(4, 8, 4, 0))
        style.configure("TNotebook.Tab", background=c("PANEL"), foreground=c("SUB"),
                        padding=(20, 10), font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", c("ACCENTO")), ("active", c("ENTRADA_FOCUS"))],
                  foreground=[("selected", c("SEL_FG")), ("active", c("TEXTO"))],
                  expand=[("selected", (1, 1, 1, 0))])
        style.layout("TNotebook.Tab", [
            ("Notebook.tab", {"sticky": "nswe", "children": [("Notebook.padding", {
                "side": "top", "sticky": "nswe", "children": [("Notebook.focus", {
                    "side": "top", "sticky": "nswe", "children": [("Notebook.label", {
                        "side": "top", "sticky": ""})]})]})]})])

        style.configure("TButton", background=c("ACCENTO"), foreground=c("SEL_FG"),
                        bordercolor=c("ACCENTO"), padding=(12, 8), font=("Segoe UI", 10, "bold"),
                        relief="flat", focuscolor=c("ACCENTO"))
        style.map("TButton",
                  background=[("active", c("HOVER")), ("pressed", c("PRESSED"))],
                  bordercolor=[("active", c("HOVER")), ("pressed", c("PRESSED"))],
                  foreground=[("disabled", c("SUB"))])

        style.configure("Sec.TButton", background=c("ENTRADA"), foreground=c("TEXTO"),
                        bordercolor=c("BORDE"), padding=(12, 8), font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Sec.TButton",
                  background=[("active", c("ENTRADA_FOCUS")), ("pressed", c("PANEL"))],
                  bordercolor=[("active", c("ACCENTO"))])

        style.configure("Ghost.TButton", background=c("BG"), foreground=c("SUB"),
                        bordercolor=c("BG"), padding=(8, 6), font=("Segoe UI", 9), relief="flat")
        style.map("Ghost.TButton",
                  background=[("active", c("PANEL"))], foreground=[("active", c("TEXTO"))],
                  bordercolor=[("active", c("BORDE"))])

        style.configure("Vertical.TScrollbar", background=c("ENTRADA"), troughcolor=c("BG"),
                        bordercolor=c("BG"), arrowcolor=c("ACCENTO2"))
        style.map("Vertical.TScrollbar", background=[("active", c("ENTRADA_FOCUS"))])
        style.configure("Horizontal.TScrollbar", background=c("ENTRADA"), troughcolor=c("BG"),
                        bordercolor=c("BG"), arrowcolor=c("ACCENTO2"))
        style.map("Horizontal.TScrollbar", background=[("active", c("ENTRADA_FOCUS"))])
        style.configure("TSeparator", background=c("BORDE"))
        root.update_idletasks()