"""
pantalla_reportes.py
RESPONSABLE: Joel
Reportes mensuales: se elige un mes y se ve su resumen, la comparacion con el
mes anterior, la tabla de todos los meses y los productos mas vendidos del mes.
Esta pantalla solo MUESTRA datos: los calculos estan en funciones/logica_reportes.py
"""
import tkinter as tk
from tkinter import ttk
import estilos
from componentes_pequenos.etiqueta import Etiqueta
from componentes_armados.tabla import Tabla
from componentes_armados.tarjeta import Tarjeta
from componentes_armados.encabezado_pagina import EncabezadoPagina
from funciones import logica_reportes

COLUMNAS_MESES = [
    ("mes", "Mes", 90),
    ("cantidad", "Ventas", 50),
    ("total", "Total", 95),
    ("variacion", "Vs. anterior", 85),
    ("grafico", "Gráfico", 90),
]
COLUMNAS_PRODUCTOS = [
    ("puesto", "#", 35),
    ("nombre", "Producto", 140),
    ("unidades", "Unid.", 55),
    ("importe", "Importe", 95),
]


def dinero(valor):
    return f"$ {valor:.2f}"


def texto_variacion(variacion):
    """12.5 -> '+12.5 %'   -3.0 -> '-3.0 %'   None -> 'sin datos'"""
    if variacion is None:
        return "sin datos"
    return f"{variacion:+.1f} %"


class PantallaReportes(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre, bg=estilos.COLORES["fondo"], padx=24, pady=16)

        EncabezadoPagina(
            self, "Reportes mensuales",
            "Resumen de cada mes y comparación con el mes anterior",
            icono=estilos.ICONOS["reportes"],
        ).pack(fill="x", pady=(0, 12))

        self.ventas = logica_reportes.cargar_ventas()
        self.meses = logica_reportes.resumen_por_mes(self.ventas)   # del mas reciente al mas antiguo

        self._armar_selector()
        self._armar_tarjetas()
        self._armar_tablas()
        self._mostrar_mes()

    # ---------- Armado ----------
    def _armar_selector(self):
        fila = tk.Frame(self, bg=estilos.COLORES["fondo"])
        fila.pack(fill="x", pady=(0, 12))
        Etiqueta(fila, "Mes a analizar:").pack(side="left", padx=(0, 10))

        nombres = [logica_reportes.nombre_del_mes(m["mes"]) for m in self.meses]
        self.lista_meses = ttk.Combobox(
            fila, state="readonly", width=22,
            font=estilos.FUENTES["normal"], values=nombres,
        )
        if nombres:
            self.lista_meses.current(0)       # por defecto: el mes mas reciente con ventas
        self.lista_meses.pack(side="left", ipady=3)
        self.lista_meses.bind("<<ComboboxSelected>>", lambda e: self._mostrar_mes())

    def _armar_tarjetas(self):
        fila = tk.Frame(self, bg=estilos.COLORES["fondo"])
        fila.pack(fill="x", pady=(0, 12))
        self.numeros = {}     # clave -> etiqueta con el numero grande
        titulos = [
            ("total", "Total vendido"),
            ("cantidad", "Ventas realizadas"),
            ("promedio", "Ticket promedio"),
            ("variacion", "Vs. mes anterior"),
        ]
        for clave, titulo in titulos:
            tarjeta = Tarjeta(fila, titulo)
            tarjeta.pack(side="left", fill="x", expand=True, padx=(0, 10))
            etiqueta = Etiqueta(tarjeta, "-", "numero", color=estilos.COLORES["primario"])
            etiqueta.pack(anchor="w")
            self.numeros[clave] = etiqueta

    def _armar_tablas(self):
        fila = tk.Frame(self, bg=estilos.COLORES["fondo"])
        fila.pack(fill="both", expand=True)

        # Izquierda: todos los meses comparados entre si
        tarjeta_meses = Tarjeta(fila, "Comparación entre meses", estilos.ICONOS["reportes"])
        tarjeta_meses.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tabla_meses = Tabla(tarjeta_meses, COLUMNAS_MESES, mensaje_vacio="Todavía no hay ventas")
        tabla_meses.arbol.config(height=8)
        tabla_meses.pack(fill="both", expand=True)

        filas = []
        for m in self.meses:
            filas.append({
                "mes": logica_reportes.nombre_del_mes(m["mes"], corto=True),
                "cantidad": m["cantidad"],
                "total": dinero(m["total"]),
                "variacion": texto_variacion(m["variacion"]),
                "grafico": m["grafico"],
            })
        tabla_meses.cargar(filas)

        # Derecha: productos mas vendidos del mes elegido
        tarjeta_prod = Tarjeta(fila, "Productos más vendidos del mes", estilos.ICONOS["productos"])
        tarjeta_prod.pack(side="left", fill="both", expand=True)
        self.tabla_productos = Tabla(
            tarjeta_prod, COLUMNAS_PRODUCTOS, mensaje_vacio="Todavía no hay ventas"
        )
        self.tabla_productos.arbol.config(height=8)
        self.tabla_productos.pack(fill="both", expand=True)

    # ---------- Se ejecuta al elegir un mes ----------
    def _mostrar_mes(self):
        posicion = self.lista_meses.current()
        if posicion < 0 or not self.meses:           # no hay ventas todavia
            for etiqueta in self.numeros.values():
                etiqueta.config(text="-")
            self.tabla_productos.cargar([])
            return

        mes = self.meses[posicion]
        self.numeros["total"].config(text=dinero(mes["total"]))
        self.numeros["cantidad"].config(text=str(mes["cantidad"]))
        self.numeros["promedio"].config(text=dinero(mes["promedio"]))
        self.numeros["variacion"].config(text=texto_variacion(mes["variacion"]))

        filas = []
        for p in logica_reportes.productos_mas_vendidos_del_mes(self.ventas, mes["mes"]):
            filas.append({
                "puesto": p["puesto"], "nombre": p["nombre"],
                "unidades": p["unidades"], "importe": dinero(p["importe"]),
            })
        self.tabla_productos.cargar(filas)
