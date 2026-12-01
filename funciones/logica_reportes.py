"""
logica_reportes.py
RESPONSABLE: Joel
Estadisticas calculadas a partir de ventas.json y productos.json.
Solo CALCULA y devuelve listas/diccionarios: no tiene nada visual.
"""
from funciones.archivos import leer_json


def cargar_ventas():
    return leer_json("ventas.json")


def cargar_productos():
    return leer_json("productos.json")


def resumen_general(ventas):
    """Cantidad de ventas, total facturado y ticket promedio."""
    cantidad = len(ventas)
    total = 0
    for venta in ventas:
        total += venta["totales"]["total"]
    promedio = total / cantidad if cantidad > 0 else 0
    return {
        "cantidad": cantidad,
        "total": round(total, 2),
        "promedio": round(promedio, 2),
    }


def ventas_por_dia(ventas):
    """
    Agrupa las ventas por fecha. Devuelve una lista de diccionarios,
    del dia mas reciente al mas antiguo:
        {"fecha": "2026-11-16", "cantidad": 3, "total": 25748.8, "grafico": "████"}
    """
    por_dia = {}
    for venta in ventas:
        dia = venta["fecha"][:10]          # "2026-11-16 08:02:12" -> "2026-11-16"
        if dia not in por_dia:
            por_dia[dia] = {"fecha": dia, "cantidad": 0, "total": 0.0}
        por_dia[dia]["cantidad"] += 1
        por_dia[dia]["total"] += venta["totales"]["total"]

    lista = sorted(por_dia.values(), key=por_fecha, reverse=True)

    # Barras de texto: la mas larga corresponde al dia que mas vendio
    mayor = max((d["total"] for d in lista), default=0)
    for dia in lista:
        dia["total"] = round(dia["total"], 2)
        largo = round(dia["total"] / mayor * 12) if mayor > 0 else 0
        dia["grafico"] = "█" * max(1, largo)
    return lista


def productos_mas_vendidos(ventas, limite=10):
    """
    Suma las unidades vendidas de cada producto y devuelve los mas vendidos:
        {"puesto": 1, "nombre": "Yerba", "unidades": 6, "importe": 21000.0}
    """
    acumulado = {}
    for venta in ventas:
        for item in venta["items"]:
            codigo = item["codigo"]
            if codigo not in acumulado:
                acumulado[codigo] = {
                    "codigo": codigo, "nombre": item["nombre"],
                    "unidades": 0, "importe": 0.0,
                }
            acumulado[codigo]["unidades"] += item["cantidad"]
            acumulado[codigo]["importe"] += item["subtotal"]

    lista = sorted(acumulado.values(), key=por_unidades, reverse=True)[:limite]
    for puesto, producto in enumerate(lista, start=1):
        producto["puesto"] = puesto
        producto["importe"] = round(producto["importe"], 2)
    return lista


def productos_stock_bajo(productos, minimo=10):
    """Productos cuyo stock es igual o menor al minimo."""
    return [p for p in productos if p["stock"] <= minimo]


# Funciones auxiliares para ordenar (sorted las usa como criterio)
def por_fecha(dia):
    return dia["fecha"]


def por_unidades(producto):
    return producto["unidades"]


# ---------- Reportes mensuales ----------
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
MESES_CORTOS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul",
                "Ago", "Sep", "Oct", "Nov", "Dic"]


def nombre_del_mes(mes, corto=False):
    """'2026-11' -> 'Noviembre 2026' (o 'Nov 2026' si corto=True)."""
    anio = mes[:4]
    numero = int(mes[5:7])
    nombres = MESES_CORTOS if corto else MESES
    return nombres[numero - 1] + " " + anio


def mes_anterior(mes):
    """'2026-11' -> '2026-10'. Para enero vuelve a diciembre del anio anterior."""
    anio = int(mes[:4])
    numero = int(mes[5:7])
    if numero == 1:
        return f"{anio - 1}-12"
    return f"{anio}-{numero - 1:02d}"


def resumen_por_mes(ventas):
    """
    Una fila por cada mes con ventas, del mas reciente al mas antiguo:
        {"mes": "2026-11", "cantidad": 5, "total": 221284.8, "promedio": 44256.96,
         "variacion": 12.5, "grafico": "████"}
    "variacion" es el cambio porcentual del total contra el MES ANTERIOR
    (el mes calendario de antes). Si ese mes no tuvo ventas, vale None.
    """
    por_mes = {}
    for venta in ventas:
        mes = venta["fecha"][:7]            # '2026-11-16 08:02:12' -> '2026-11'
        if mes not in por_mes:
            por_mes[mes] = {"mes": mes, "cantidad": 0, "total": 0.0}
        por_mes[mes]["cantidad"] += 1
        por_mes[mes]["total"] += venta["totales"]["total"]

    for fila in por_mes.values():
        fila["total"] = round(fila["total"], 2)
        fila["promedio"] = round(fila["total"] / fila["cantidad"], 2)

    mayor = max((f["total"] for f in por_mes.values()), default=0)
    for fila in por_mes.values():
        previo = por_mes.get(mes_anterior(fila["mes"]))
        if previo is None or previo["total"] == 0:
            fila["variacion"] = None
        else:
            fila["variacion"] = round((fila["total"] - previo["total"]) / previo["total"] * 100, 1)
        largo = round(fila["total"] / mayor * 12) if mayor > 0 else 0
        fila["grafico"] = "█" * max(1, largo)

    return sorted(por_mes.values(), key=por_mes_clave, reverse=True)


def productos_mas_vendidos_del_mes(ventas, mes, limite=10):
    """Lo mismo que productos_mas_vendidos, pero solo con las ventas de ese mes."""
    del_mes = [v for v in ventas if v["fecha"][:7] == mes]
    return productos_mas_vendidos(del_mes, limite)


def por_mes_clave(fila):
    return fila["mes"]
