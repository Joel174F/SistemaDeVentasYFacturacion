"""
logica_control.py
RESPONSABLE: Joel
Calculos de la pantalla Control: resumen del dia, productos, economia.
Solo calcula y devuelve listas/diccionarios: no tiene nada visual.

Datos que usa: ventas.json, productos.json y costos.json (precios de compra).
"""
from datetime import datetime
from funciones.archivos import leer_json
from funciones import logica_reportes


def cargar_ventas():
    return leer_json("ventas.json")


def cargar_productos():
    return leer_json("productos.json")


def cargar_costos():
    return leer_json("costos.json")


def fecha_de_hoy():
    return datetime.now().strftime("%Y-%m-%d")


def costos_por_codigo(costos):
    """Convierte la lista de costos en un diccionario {codigo: precio_compra}."""
    return {c["codigo"]: c["precio_compra"] for c in costos}


# ---------- Resumen ----------
def resumen_del_dia(ventas, dia):
    """Cantidad de ventas y total vendido en un dia (formato 'AAAA-MM-DD')."""
    cantidad = 0
    total = 0.0
    for venta in ventas:
        if venta["fecha"][:10] == dia:
            cantidad += 1
            total += venta["totales"]["total"]
    return {"cantidad": cantidad, "total": round(total, 2)}


def productos_con_poco_stock(productos, minimo=10):
    return [p for p in productos if p["stock"] <= minimo]


def ventas_ultimos_dias(ventas, cantidad=7):
    """
    Devuelve (etiquetas, valores) de los ultimos dias con ventas,
    del mas antiguo al mas reciente, listos para el grafico.
    """
    dias = logica_reportes.ventas_por_dia(ventas)[:cantidad]   # vienen del mas reciente al mas antiguo
    dias.reverse()
    etiquetas = [d["fecha"][8:10] + "/" + d["fecha"][5:7] for d in dias]   # '2026-11-16' -> '16/11'
    valores = [d["total"] for d in dias]
    return etiquetas, valores


# ---------- Productos ----------
def estadisticas_por_producto(ventas, productos):
    """
    Una fila por cada producto del catalogo (incluidos los que no vendieron nada):
        {"codigo", "nombre", "unidades", "importe", "stock", "grafico"}
    Ordenadas de mas a menos vendido.
    """
    filas = {}
    for p in productos:
        filas[p["codigo"]] = {
            "codigo": p["codigo"], "nombre": p["nombre"],
            "unidades": 0, "importe": 0.0, "stock": p["stock"],
        }

    for venta in ventas:
        for item in venta["items"]:
            codigo = item["codigo"]
            if codigo not in filas:     # producto que ya no esta en el catalogo
                filas[codigo] = {
                    "codigo": codigo, "nombre": item["nombre"],
                    "unidades": 0, "importe": 0.0, "stock": 0,
                }
            filas[codigo]["unidades"] += item["cantidad"]
            filas[codigo]["importe"] += item["subtotal"]

    lista = sorted(filas.values(), key=por_unidades, reverse=True)
    mayor = lista[0]["unidades"] if lista else 0
    for fila in lista:
        fila["importe"] = round(fila["importe"], 2)
        largo = round(fila["unidades"] / mayor * 12) if mayor > 0 else 0
        fila["grafico"] = "█" * largo
    return lista


def producto_mas_vendido(estadisticas):
    """El primero de la lista, si vendio algo."""
    if estadisticas and estadisticas[0]["unidades"] > 0:
        return estadisticas[0]
    return None


def productos_sin_ventas(estadisticas):
    return [fila for fila in estadisticas if fila["unidades"] == 0]


# ---------- Control economico ----------
def calcular_economia(ventas, productos, costos):
    """
    Numeros del control economico. Solo cuenta con costo los productos que
    tienen precio de compra cargado.
      invertido = costo de lo vendido + costo del stock actual
      ingresos  = ventas netas (con descuento, sin IVA)
      ganancia  = ingresos de los productos con costo - su costo
    """
    por_codigo = costos_por_codigo(costos)

    stock_a_costo = 0.0
    stock_a_venta = 0.0
    productos_sin_costo = 0
    for p in productos:
        stock_a_venta += p["stock"] * p["precio"]
        if p["codigo"] in por_codigo:
            stock_a_costo += p["stock"] * por_codigo[p["codigo"]]
        else:
            productos_sin_costo += 1

    ingresos = 0.0
    iva = 0.0
    ingresos_con_costo = 0.0
    costo_vendido = 0.0
    items_sin_costo = 0
    for venta in ventas:
        t = venta["totales"]
        ingresos += t["neto"]
        iva += t["iva"]
        factor = 1 - t["porcentaje_descuento"] / 100     # el descuento baja lo que se cobra por cada item
        for item in venta["items"]:
            costo = por_codigo.get(item["codigo"])
            if costo is None:
                items_sin_costo += 1
            else:
                ingresos_con_costo += item["subtotal"] * factor
                costo_vendido += item["cantidad"] * costo

    return {
        "invertido": round(costo_vendido + stock_a_costo, 2),
        "stock_a_costo": round(stock_a_costo, 2),
        "stock_a_venta": round(stock_a_venta, 2),
        "ingresos": round(ingresos, 2),
        "iva": round(iva, 2),
        "ganancia": round(ingresos_con_costo - costo_vendido, 2),
        "costo_vendido": round(costo_vendido, 2),
        "productos_sin_costo": productos_sin_costo,
        "items_sin_costo": items_sin_costo,
    }


def margen_por_producto(productos, costos):
    """
    Diferencia entre el precio de compra y el de venta de cada producto:
        {"nombre", "costo", "precio", "diferencia", "porcentaje", "stock"}
    Si no hay costo cargado, "costo", "diferencia" y "porcentaje" valen None.
    """
    por_codigo = costos_por_codigo(costos)
    filas = []
    for p in productos:
        costo = por_codigo.get(p["codigo"])
        if costo is None:
            diferencia = None
            porcentaje = None
        else:
            diferencia = round(p["precio"] - costo, 2)
            porcentaje = round(diferencia / costo * 100, 1)
        filas.append({
            "nombre": p["nombre"], "costo": costo, "precio": p["precio"],
            "diferencia": diferencia, "porcentaje": porcentaje, "stock": p["stock"],
        })
    return filas


def por_unidades(fila):
    return fila["unidades"]
