"""
grafico_barras.py  (COMPONENTE ARMADO)
Grafico de barras dibujado sobre un Canvas, sin librerias externas.
    grafico = GraficoBarras(self, alto=220)
    grafico.pack(fill='both', expand=True)
    grafico.cargar(['14/11', '15/11'], [25000.0, 10672.2])

calcular_barras() es una funcion aparte que SOLO hace la geometria (dónde va
cada barra): asi se puede probar sin abrir ninguna ventana.
"""
import tkinter as tk
import estilos


def calcular_barras(valores, ancho, alto, margen_sup=28, margen_inf=28, margen_lat=20):
    """Devuelve una lista de diccionarios con la posicion de cada barra."""
    cantidad = len(valores)
    if cantidad == 0 or ancho <= 2 * margen_lat:
        return []

    mayor = max(valores) or 1                  # evita dividir por cero
    espacio = (ancho - 2 * margen_lat) / cantidad
    ancho_barra = min(espacio * 0.6, 70)
    alto_util = alto - margen_sup - margen_inf
    base = alto - margen_inf

    barras = []
    for posicion, valor in enumerate(valores):
        centro = margen_lat + espacio * (posicion + 0.5)
        altura = valor / mayor * alto_util
        if valor > 0:
            altura = max(altura, 3)            # que una venta chica igual se vea
        barras.append({
            "x1": centro - ancho_barra / 2, "x2": centro + ancho_barra / 2,
            "y1": base - altura, "y2": base, "centro": centro, "base": base,
        })
    return barras


class GraficoBarras(tk.Canvas):
    def __init__(self, padre, alto=220):
        super().__init__(
            padre, height=alto, bg=estilos.COLORES["blanco"], highlightthickness=0
        )
        self.etiquetas = []
        self.valores = []
        self.bind("<Configure>", lambda evento: self._dibujar())

    def cargar(self, etiquetas, valores):
        self.etiquetas = list(etiquetas)
        self.valores = list(valores)
        self._dibujar()

    def _dibujar(self):
        self.delete("all")
        ancho = self.winfo_width()
        alto = self.winfo_height()

        if not self.valores:
            self.create_text(
                ancho / 2, alto / 2, text="Todavía no hay ventas",
                fill=estilos.COLORES["texto_suave"], font=estilos.FUENTES["normal"],
            )
            return

        barras = calcular_barras(self.valores, ancho, alto)
        if barras:    # linea de base
            self.create_line(10, barras[0]["base"], ancho - 10, barras[0]["base"],
                             fill=estilos.COLORES["borde"])

        for barra, etiqueta, valor in zip(barras, self.etiquetas, self.valores):
            self.create_rectangle(
                barra["x1"], barra["y1"], barra["x2"], barra["y2"],
                fill=estilos.COLORES["primario"], outline=estilos.COLORES["primario"],
            )
            self.create_text(                   # importe sobre la barra
                barra["centro"], barra["y1"] - 10, text=f"$ {valor:.0f}",
                fill=estilos.COLORES["texto"], font=estilos.FUENTES["chica"],
            )
            self.create_text(                   # fecha debajo
                barra["centro"], barra["base"] + 14, text=etiqueta,
                fill=estilos.COLORES["texto_suave"], font=estilos.FUENTES["chica"],
            )
