"""
logica_costos.py
RESPONSABLE: Joel
Precios de compra y proveedores. Se guardan en datos/costos.json, aparte de
productos.json, para no cambiar el formato de los productos.

Cada costo es un diccionario:
    {"codigo": 1, "proveedor": "Distribuidora Sur", "precio_compra": 2000.0}
"codigo" es el codigo del producto al que corresponde.

Las funciones que modifican datos devuelven (ok, mensaje), igual que en el resto del proyecto.
"""
from funciones.archivos import leer_json, guardar_json

ARCHIVO = "costos.json"


def cargar_costos():
    return leer_json(ARCHIVO)


def guardar_costo(codigo, proveedor, precio_compra):
    """Agrega el costo de un producto o actualiza el que ya tenia."""
    try:
        precio = float(precio_compra)
    except ValueError:
        return False, "El precio de compra debe ser un numero."
    if precio <= 0:
        return False, "El precio de compra debe ser mayor a 0."

    costos = cargar_costos()
    nuevo = {"codigo": codigo, "proveedor": proveedor.strip(), "precio_compra": round(precio, 2)}

    for posicion, costo in enumerate(costos):
        if costo["codigo"] == codigo:
            costos[posicion] = nuevo          # ya existia: lo reemplazamos
            guardar_json(ARCHIVO, costos)
            return True, "Costo actualizado."

    costos.append(nuevo)
    guardar_json(ARCHIVO, costos)
    return True, "Costo guardado."


def quitar_costo(codigo):
    costos = cargar_costos()
    restantes = [c for c in costos if c["codigo"] != codigo]
    if len(restantes) == len(costos):
        return False, "Ese producto no tiene un costo cargado."
    guardar_json(ARCHIVO, restantes)
    return True, "Costo eliminado."


def precio_sugerido(costo, porcentaje):
    """Precio de venta para ganar ese porcentaje sobre el costo."""
    return round(costo * (1 + porcentaje / 100), 2)


def aplicar_precio_a_producto(codigo, precio):
    """
    Cambia SOLO el precio de venta del producto en productos.json.
    El nombre, el stock y los demas productos no se tocan.
    Las ventas ya hechas conservan el precio al que se vendieron.
    """
    try:
        precio = round(float(precio), 2)
    except ValueError:
        return False, "El precio debe ser un numero."
    if precio <= 0:
        return False, "El precio debe ser mayor a 0."

    productos = leer_json("productos.json")
    for producto in productos:
        if producto["codigo"] == codigo:
            producto["precio"] = precio
            guardar_json("productos.json", productos)
            return True, "Precio de venta actualizado."
    return False, "El producto ya no existe."
