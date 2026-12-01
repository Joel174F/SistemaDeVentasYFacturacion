"""
pantalla_control.py
RESPONSABLE: Joel
Pantalla extra con cuatro pestañas:
  Resumen   -> numeros del dia y grafico de ventas
  Productos -> mas y menos vendidos, productos sin ventas
  Economia  -> inversion, valor del stock, ingresos y ganancia
  Costos    -> cargar proveedor y precio de compra de cada producto
Esta pantalla solo MUESTRA datos: los calculos estan en
funciones/logica_control.py y funciones/logica_costos.py
"""
import tkinter as tk
from tkinter import ttk, messagebox
import estilos
from componentes_pequenos.etiqueta import Etiqueta
from componentes_pequenos.boton import Boton
from componentes_armados.campo_formulario import CampoFormulario
from componentes_armados.tabla import Tabla
from componentes_armados.tarjeta import Tarjeta
from componentes_armados.encabezado_pagina import EncabezadoPagina
from componentes_armados.grafico_barras import GraficoBarras
from funciones import logica_control, logica_costos

COLUMNAS_PRODUCTOS = [
    ("nombre", "Producto", 170),
    ("unidades", "Unidades", 70),
    ("importe", "Importe", 100),
    ("stock", "Stock", 60),
    ("grafico", "Comparación", 130),
]
COLUMNAS_SIN_VENTAS = [
    ("nombre", "Producto", 170),
    ("stock", "Stock", 60),
]
COLUMNAS_MARGEN = [
    ("nombre", "Producto", 170),
    ("costo", "Compra", 90),
    ("precio", "Venta", 90),
    ("diferencia", "Diferencia", 90),
    ("porcentaje", "Ganancia %", 90),
    ("stock", "Stock", 60),
]
COLUMNAS_COSTOS = [
    ("producto", "Producto", 160),
    ("proveedor", "Proveedor", 120),
    ("compra", "Precio compra", 100),
    ("venta", "Venta actual", 100),
]


def dinero(valor):
    return f"$ {valor:.2f}"


class PantallaControl(tk.Frame):
    def __init__(self, padre):
        super().__init__(padre, bg=estilos.COLORES["fondo"], padx=24, pady=16)

        EncabezadoPagina(
            self, "Control del negocio",
            "Resumen, productos, economía y costos de mercadería",
            icono=estilos.ICONOS["control"],
        ).pack(fill="x", pady=(0, 12))

        self._estilo_pestanas()
        self.notebook = ttk.Notebook(self, style="Mi.TNotebook")
        self.notebook.pack(fill="both", expand=True)

        # Cada pestaña tiene una funcion que la dibuja. Se guardan para
        # poder volver a dibujarlas (con datos nuevos) cuando se cambia de pestaña.
        self.constructores = {}
        pestanas = [
            ("Resumen", self._pestana_resumen),
            ("Productos", self._pestana_productos),
            ("Economía", self._pestana_economia),
            ("Costos", self._pestana_costos),
        ]
        for titulo, constructor in pestanas:
            marco = tk.Frame(self.notebook, bg=estilos.COLORES["fondo"], pady=12)
            self.notebook.add(marco, text=f"   {titulo}   ")
            self.constructores[str(marco)] = constructor
            constructor(marco)

        self.notebook.bind("<<NotebookTabChanged>>", self._al_cambiar_pestana)

    # ---------- Pestañas: armado general ----------
    def _estilo_pestanas(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("Mi.TNotebook", background=estilos.COLORES["fondo"], borderwidth=0)
        estilo.configure(
            "Mi.TNotebook.Tab", padding=(14, 8), font=estilos.FUENTES["boton"],
            background=estilos.COLORES["borde"], foreground=estilos.COLORES["texto"],
        )
        estilo.map(
            "Mi.TNotebook.Tab",
            background=[("selected", estilos.COLORES["blanco"])],
            foreground=[("selected", estilos.COLORES["primario"])],
        )

    def _al_cambiar_pestana(self, evento):
        """Al entrar a una pestaña se vuelve a dibujar, para mostrar datos al dia."""
        identificador = self.notebook.select()
        constructor = self.constructores.get(identificador)
        if constructor is None:
            return
        marco = self.notebook.nametowidget(identificador)
        for hijo in marco.winfo_children():
            hijo.destroy()
        constructor(marco)

    def _fila_de_tarjetas(self, padre, datos):
        """Una fila de tarjetas con un numero grande: datos = [(titulo, valor), ...]."""
        fila = tk.Frame(padre, bg=estilos.COLORES["fondo"])
        fila.pack(fill="x", pady=(0, 12))
        for titulo, valor in datos:
            tarjeta = Tarjeta(fila, titulo)
            tarjeta.pack(side="left", fill="x", expand=True, padx=(0, 10))
            Etiqueta(tarjeta, valor, "numero", color=estilos.COLORES["primario"]).pack(anchor="w")

    # ---------- Pestaña 1: Resumen ----------
    def _pestana_resumen(self, marco):
        ventas = logica_control.cargar_ventas()
        productos = logica_control.cargar_productos()
        costos = logica_control.cargar_costos()

        hoy = logica_control.resumen_del_dia(ventas, logica_control.fecha_de_hoy())
        estadisticas = logica_control.estadisticas_por_producto(ventas, productos)
        mas_vendido = logica_control.producto_mas_vendido(estadisticas)
        economia = logica_control.calcular_economia(ventas, productos, costos)
        poco_stock = logica_control.productos_con_poco_stock(productos)

        self._fila_de_tarjetas(marco, [
            ("Vendido hoy", dinero(hoy["total"])),
            ("Ventas hoy", str(hoy["cantidad"])),
            ("Más vendido", mas_vendido["nombre"] if mas_vendido else "-"),
            ("Ganancia estimada", dinero(economia["ganancia"])),
            ("Stock bajo", f"{len(poco_stock)} prod."),
        ])

        tarjeta = Tarjeta(marco, "Ventas de los últimos días", estilos.ICONOS["reportes"])
        tarjeta.pack(fill="both", expand=True)
        grafico = GraficoBarras(tarjeta, alto=220)
        grafico.pack(fill="both", expand=True)
        etiquetas, valores = logica_control.ventas_ultimos_dias(ventas)
        grafico.cargar(etiquetas, valores)

        if economia["productos_sin_costo"] > 0:
            Etiqueta(
                marco,
                "La ganancia solo cuenta los productos con precio de compra cargado (pestaña Costos).",
                "chica",
            ).pack(fill="x", pady=(8, 0))

    # ---------- Pestaña 2: Productos ----------
    def _pestana_productos(self, marco):
        ventas = logica_control.cargar_ventas()
        productos = logica_control.cargar_productos()
        estadisticas = logica_control.estadisticas_por_producto(ventas, productos)
        sin_ventas = logica_control.productos_sin_ventas(estadisticas)

        # Derecha: productos que no se vendieron
        tarjeta_sin = Tarjeta(marco, "Productos sin ventas", estilos.ICONOS["productos"])
        tarjeta_sin.pack(side="right", fill="y")
        tabla_sin = Tabla(tarjeta_sin, COLUMNAS_SIN_VENTAS,
                          mensaje_vacio="Todos los productos\ntuvieron ventas")
        tabla_sin.arbol.config(height=8)
        tabla_sin.pack(fill="both", expand=True)
        tabla_sin.cargar(sin_ventas)

        # Izquierda: cantidad vendida y dinero por producto, comparados entre si
        tarjeta = Tarjeta(marco, "Cantidad vendida y dinero generado", estilos.ICONOS["reportes"])
        tarjeta.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tabla = Tabla(tarjeta, COLUMNAS_PRODUCTOS, mensaje_vacio="Todavía no hay productos")
        tabla.arbol.config(height=8)
        tabla.pack(fill="both", expand=True)

        filas = []
        for fila in estadisticas:
            filas.append({
                "nombre": fila["nombre"], "unidades": fila["unidades"],
                "importe": dinero(fila["importe"]), "stock": fila["stock"],
                "grafico": fila["grafico"],
            })
        tabla.cargar(filas)

    # ---------- Pestaña 3: Control económico ----------
    def _pestana_economia(self, marco):
        ventas = logica_control.cargar_ventas()
        productos = logica_control.cargar_productos()
        costos = logica_control.cargar_costos()
        e = logica_control.calcular_economia(ventas, productos, costos)

        self._fila_de_tarjetas(marco, [
            ("Total invertido en mercadería", dinero(e["invertido"])),
            ("Stock a precio de compra", dinero(e["stock_a_costo"])),
            ("Stock a precio de venta", dinero(e["stock_a_venta"])),
        ])
        self._fila_de_tarjetas(marco, [
            ("Ingresos por ventas (sin IVA)", dinero(e["ingresos"])),
            ("Ganancia estimada", dinero(e["ganancia"])),
            ("IVA cobrado", dinero(e["iva"])),
        ])

        tarjeta = Tarjeta(marco, "Costo de compra vs. precio de venta", estilos.ICONOS["productos"])
        tarjeta.pack(fill="both", expand=True)
        tabla = Tabla(tarjeta, COLUMNAS_MARGEN, mensaje_vacio="Todavía no hay productos")
        tabla.arbol.config(height=5)
        tabla.pack(fill="both", expand=True)

        filas = []
        for m in logica_control.margen_por_producto(productos, costos):
            sin_costo = m["costo"] is None
            filas.append({
                "nombre": m["nombre"],
                "costo": "sin cargar" if sin_costo else dinero(m["costo"]),
                "precio": dinero(m["precio"]),
                "diferencia": "-" if sin_costo else dinero(m["diferencia"]),
                "porcentaje": "-" if sin_costo else f"{m['porcentaje']:g} %",
                "stock": m["stock"],
            })
        tabla.cargar(filas)

        nota = ("Invertido = costo de lo vendido + costo del stock actual. "
                "La ganancia solo cuenta los productos con precio de compra cargado.")
        if e["productos_sin_costo"] > 0:
            nota += f" Faltan cargar {e['productos_sin_costo']} producto(s) en la pestaña Costos."
        Etiqueta(marco, nota, "chica").pack(fill="x", pady=(8, 0))

    # ---------- Pestaña 4: Costos y precios ----------
    def _pestana_costos(self, marco):
        self._productos_costos = logica_control.cargar_productos()

        # Izquierda: formulario
        tarjeta_form = Tarjeta(marco, "Cargar costo y proveedor", estilos.ICONOS["productos"])
        tarjeta_form.pack(side="left", fill="y", padx=(0, 12))

        Etiqueta(tarjeta_form, "Producto").pack(fill="x")
        self.cb_producto = ttk.Combobox(
            tarjeta_form, state="readonly", font=estilos.FUENTES["normal"],
            values=[f"{p['codigo']} - {p['nombre']}" for p in self._productos_costos],
        )
        self.cb_producto.pack(fill="x", ipady=3, pady=(0, 10))

        self.campo_proveedor = CampoFormulario(tarjeta_form, "Proveedor")
        self.campo_proveedor.pack(fill="x")
        self.campo_compra = CampoFormulario(tarjeta_form, "Precio de compra")
        self.campo_compra.pack(fill="x")
        self.campo_porcentaje = CampoFormulario(tarjeta_form, "Ganancia deseada (%)")
        self.campo_porcentaje.pack(fill="x")
        self.campo_porcentaje.escribir(30)

        self.etiqueta_sugerido = Etiqueta(tarjeta_form, "Precio de venta sugerido: -")
        self.etiqueta_sugerido.pack(fill="x", pady=(0, 10))
        # El precio sugerido se recalcula mientras se escribe
        self.campo_compra.campo.bind("<KeyRelease>", lambda e: self._actualizar_sugerido())
        self.campo_porcentaje.campo.bind("<KeyRelease>", lambda e: self._actualizar_sugerido())

        Boton(tarjeta_form, "Guardar costo", self._guardar_costo,
              icono=estilos.ICONOS["ok"]).pack(fill="x", pady=2)
        Boton(tarjeta_form, "Aplicar precio sugerido", self._aplicar_precio_sugerido,
              tipo="exito", icono=estilos.ICONOS["ok"]).pack(fill="x", pady=2)
        Boton(tarjeta_form, "Quitar costo", self._quitar_costo, tipo="peligro",
              icono=estilos.ICONOS["quitar"]).pack(fill="x", pady=2)

        # Derecha: costos cargados
        tarjeta_tabla = Tarjeta(marco, "Costos cargados", estilos.ICONOS["reportes"])
        tarjeta_tabla.pack(side="left", fill="both", expand=True)
        self.tabla_costos = Tabla(
            tarjeta_tabla, COLUMNAS_COSTOS, al_seleccionar=self._al_elegir_costo,
            mensaje_vacio="Todavía no cargaste ningún costo",
        )
        self.tabla_costos.arbol.config(height=8)
        self.tabla_costos.pack(fill="both", expand=True)
        self._recargar_costos()

    def _recargar_costos(self):
        nombres = {p["codigo"]: p for p in self._productos_costos}
        filas = []
        for costo in logica_control.cargar_costos():
            producto = nombres.get(costo["codigo"])
            filas.append({
                "codigo": costo["codigo"],
                "producto": producto["nombre"] if producto else "(producto eliminado)",
                "proveedor": costo["proveedor"] or "-",
                "compra": dinero(costo["precio_compra"]),
                "venta": dinero(producto["precio"]) if producto else "-",
                "proveedor_real": costo["proveedor"],
                "precio_compra": costo["precio_compra"],
            })
        self.tabla_costos.cargar(filas)

    def _al_elegir_costo(self, fila):
        """Al hacer clic en una fila, sus datos pasan al formulario para editarlos."""
        for posicion, producto in enumerate(self._productos_costos):
            if producto["codigo"] == fila["codigo"]:
                self.cb_producto.current(posicion)
        self.campo_proveedor.escribir(fila["proveedor_real"])
        self.campo_compra.escribir(fila["precio_compra"])
        self._actualizar_sugerido()

    def _actualizar_sugerido(self):
        try:
            costo = float(self.campo_compra.obtener())
            porcentaje = float(self.campo_porcentaje.obtener() or 0)
            sugerido = logica_costos.precio_sugerido(costo, porcentaje)
            self.etiqueta_sugerido.config(text=f"Precio de venta sugerido: {dinero(sugerido)}")
        except ValueError:
            self.etiqueta_sugerido.config(text="Precio de venta sugerido: -")

    def _guardar_costo(self):
        posicion = self.cb_producto.current()
        if posicion < 0:
            messagebox.showwarning("Atencion", "Elegi un producto de la lista.")
            return
        codigo = self._productos_costos[posicion]["codigo"]
        ok, mensaje = logica_costos.guardar_costo(
            codigo, self.campo_proveedor.obtener(), self.campo_compra.obtener()
        )
        if ok:
            messagebox.showinfo("Listo", mensaje)
            self._recargar_costos()
            self.campo_proveedor.limpiar()
            self.campo_compra.limpiar()
            self.cb_producto.set("")          # obliga a elegir el producto siguiente
            self._actualizar_sugerido()
        else:
            messagebox.showwarning("Atencion", mensaje)

    def _aplicar_precio_sugerido(self):
        """Cambia el precio de venta del producto por el precio sugerido."""
        posicion = self.cb_producto.current()
        if posicion < 0:
            messagebox.showwarning("Atencion", "Elegi un producto de la lista.")
            return
        try:
            costo = float(self.campo_compra.obtener())
            porcentaje = float(self.campo_porcentaje.obtener() or 0)
        except ValueError:
            messagebox.showwarning("Atencion", "Revisa el precio de compra y el porcentaje.")
            return

        producto = self._productos_costos[posicion]
        nuevo = logica_costos.precio_sugerido(costo, porcentaje)
        pregunta = (f"El precio de '{producto['nombre']}' pasa de "
                    f"{dinero(producto['precio'])} a {dinero(nuevo)}.\n\n¿Confirmás el cambio?")
        if not messagebox.askyesno("Confirmar cambio de precio", pregunta):
            return

        # Primero se guarda el costo, para que aparezca en la tabla de costos cargados
        ok, mensaje = logica_costos.guardar_costo(
            producto["codigo"], self.campo_proveedor.obtener(), self.campo_compra.obtener()
        )
        if not ok:
            messagebox.showwarning("Atencion", mensaje)
            return

        # Despues se cambia el precio de venta del producto
        ok, mensaje = logica_costos.aplicar_precio_a_producto(producto["codigo"], nuevo)
        if ok:
            messagebox.showinfo("Listo", "Costo guardado y precio de venta actualizado.")
            self._productos_costos = logica_control.cargar_productos()   # datos al dia
            self._recargar_costos()
            self.campo_proveedor.limpiar()
            self.campo_compra.limpiar()
            self.cb_producto.set("")          # obliga a elegir el producto siguiente
            self._actualizar_sugerido()
        else:
            messagebox.showwarning("Atencion", mensaje)

    def _quitar_costo(self):
        posicion = self.cb_producto.current()
        if posicion < 0:
            messagebox.showwarning("Atencion", "Elegi un producto de la lista.")
            return
        ok, mensaje = logica_costos.quitar_costo(self._productos_costos[posicion]["codigo"])
        if ok:
            messagebox.showinfo("Listo", mensaje)
            self._recargar_costos()
        else:
            messagebox.showwarning("Atencion", mensaje)
