"""Vistas analíticas y cálculos del Análisis Exploratorio de Datos (Bloque 4, 2018-2025)."""

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from .config import (
    ANIOS_COMPLETOS,
    CIFRAS_CONTROL,
    COLS_FINANCIERAS,
    COLUMNAS_CONTABLES_ESPERADAS,
    DEPARTAMENTOS_MERCANCIA,
    FECHA_FIN_EDA,
    FECHA_INICIO_EDA,
    FILAS_CONTABLES_ESPERADAS,
    MESES_ES,
    TIENDAS_FISICAS,
    UBICACIONES_OPERATIVAS,
    UMBRAL_POLITICA_DEVOLUCION,
    VENTAS_NETAS_CONTROL,
)
from .datos import validar_nulos


@dataclass
class VistaEDA:
    """Contenedor de vistas derivadas del tramo 2018-2025 sin alterar df."""

    df_eda: pd.DataFrame
    fecha: pd.Series
    fecha_eda: pd.Series
    ventas_netas_eda: float
    filas_excluidas_2026: int
    ventas_excluidas_2026: float
    es_devolucion: pd.Series
    es_operativa: pd.Series
    devoluciones_fin: pd.DataFrame
    aux: pd.DataFrame
    tickets: pd.DataFrame
    tickets_venta: pd.DataFrame
    semanal_eda_empresa: pd.DataFrame
    semanal_eda_fisicas: pd.DataFrame
    semanal_eda_web: pd.DataFrame
    panel_semanal_eda: pd.DataFrame
    resumen_segmentos: pd.DataFrame


def _construir_serie_semanal_eda(datos_fuente: pd.DataFrame, fechas_fuente: pd.Series) -> pd.DataFrame:
    """Agrega net_sales por semana cerrada W-SAT de domingo a sábado en 2018-2025."""
    s = (
        pd.Series(datos_fuente["net_sales"].to_numpy(), index=fechas_fuente)
        .resample("W-SAT")
        .sum(min_count=1)
        .to_frame("venta_neta")
    )
    cerradas = (
        (s.index - pd.Timedelta(days=6) >= pd.Timestamp(FECHA_INICIO_EDA))
        & (s.index < pd.Timestamp(FECHA_FIN_EDA))
    )
    return s.loc[cerradas].copy()


def construir_vista_eda(
    df: pd.DataFrame,
    nulos_rezago_esperados: int,
    fecha_inicio: str = FECHA_INICIO_EDA,
    fecha_fin: str = FECHA_FIN_EDA,
) -> VistaEDA:
    """Verifica el balance contable y construye las vistas, tickets y series semanales del EDA."""
    assert df.shape == (FILAS_CONTABLES_ESPERADAS, COLUMNAS_CONTABLES_ESPERADAS), (
        "Dimensiones inesperadas del dataset"
    )
    validar_nulos(df, nulos_rezago_esperados)
    assert abs(df["net_sales"].sum() - VENTAS_NETAS_CONTROL) < 0.01, "Descuadre de ventas netas"

    fecha = pd.to_datetime(df["date"])
    mascara_eda = fecha.ge(fecha_inicio) & fecha.lt(fecha_fin)
    df_eda = df.loc[mascara_eda]
    fecha_eda = fecha.loc[mascara_eda]
    ventas_netas_eda = float(df_eda["net_sales"].sum())
    filas_excluidas_2026 = int((~mascara_eda).sum())
    ventas_excluidas_2026 = float(df.loc[~mascara_eda, "net_sales"].sum())

    es_devolucion = df_eda["is_return"]
    es_operativa = df_eda["location_name"].isin(UBICACIONES_OPERATIVAS)

    devoluciones_fin = df_eda.loc[es_devolucion, COLS_FINANCIERAS + ["return_lag_days"]].copy()
    devoluciones_fin["return_lag_days_analisis"] = devoluciones_fin["return_lag_days"].clip(
        upper=UMBRAL_POLITICA_DEVOLUCION
    )

    aux = pd.DataFrame({
        "anio": fecha_eda.dt.year,
        "mes": fecha_eda.dt.month,
        "trimestre": fecha_eda.dt.quarter,
        "anio_minorista": df_eda["retail_year"],
        "trimestre_minorista": df_eda["retail_quarter"],
        "semana_minorista": df_eda["retail_week"],
        "ubicacion": df_eda["location_name"],
        "es_web": df_eda["is_web"],
        "venta_neta": df_eda["net_sales"],
        "venta_bruta": df_eda["gross_sales"].where(~es_devolucion, 0.0),
        "devuelto": (-df_eda["net_sales"]).where(es_devolucion, 0.0),
    })

    tickets = df_eda.groupby("receipt_id").agg(
        importe=("net_sales", "sum"),
        lineas=("line_id", "size"),
        ubicacion=("location_name", "first"),
        es_web=("is_web", "first"),
        cliente=("customer_id", "first"),
        fecha_ticket=("date", "first"),
        con_devolucion=("is_return", "any"),
    )
    tickets_venta = tickets[~tickets["con_devolucion"]]

    semanal_emp = _construir_serie_semanal_eda(df_eda, fecha_eda)
    masc_fis = df_eda["location_name"].isin(TIENDAS_FISICAS)
    semanal_fis = _construir_serie_semanal_eda(df_eda.loc[masc_fis], fecha_eda.loc[masc_fis])
    masc_web = df_eda["location_name"].eq("Web Warehouse")
    semanal_web = _construir_serie_semanal_eda(df_eda.loc[masc_web], fecha_eda.loc[masc_web])

    panel_semanal = (
        df_eda.loc[es_operativa, ["location_name", "net_sales"]]
        .assign(date=fecha_eda.loc[es_operativa])
        .groupby(["location_name", pd.Grouper(key="date", freq="W-SAT")])["net_sales"]
        .sum(min_count=1)
        .reset_index()
        .rename(columns={"net_sales": "venta_neta"})
    )
    panel_semanal = panel_semanal.loc[
        (panel_semanal["date"] - pd.Timedelta(days=6) >= pd.Timestamp(fecha_inicio))
        & (panel_semanal["date"] < pd.Timestamp(fecha_fin))
    ].copy()

    segmentos = {
        "Líneas de devolución (is_return)": es_devolucion,
        "Ventas mayoristas (is_wholesale)": df_eda["is_wholesale"],
        "Departamento System (cargos y misceláneos)": df_eda["department"] == "System",
        "Ubicaciones no operativas (pop-ups y administrativas)": ~es_operativa,
        "Cliente anónimo (CLIENTE_ANONIMO)": df_eda["customer_id"] == "CLIENTE_ANONIMO",
        "Ventas con importe neto cero": ~es_devolucion & (df_eda["net_sales"] == 0),
        "Ventas con costo cero (cogs == 0)": ~es_devolucion & (df_eda["cogs"] == 0),
    }
    resumen_seg = pd.DataFrame({
        "Líneas": {k: int(m.sum()) for k, m in segmentos.items()},
        "% de líneas": {k: m.mean() * 100 for k, m in segmentos.items()},
        "Ventas netas (USD)": {k: df_eda.loc[m, "net_sales"].sum() for k, m in segmentos.items()},
    })
    resumen_seg["% de ventas netas"] = resumen_seg["Ventas netas (USD)"] / ventas_netas_eda * 100
    resumen_formateado = pd.DataFrame({
        "Líneas": resumen_seg["Líneas"].map("{:,.0f}".format),
        "% de líneas": resumen_seg["% de líneas"].map("{:.2f}%".format),
        "Ventas netas (USD)": resumen_seg["Ventas netas (USD)"].map("${:,.0f}".format),
        "% de ventas netas": resumen_seg["% de ventas netas"].map("{:.2f}%".format),
    })

    return VistaEDA(
        df_eda=df_eda,
        fecha=fecha,
        fecha_eda=fecha_eda,
        ventas_netas_eda=ventas_netas_eda,
        filas_excluidas_2026=filas_excluidas_2026,
        ventas_excluidas_2026=ventas_excluidas_2026,
        es_devolucion=es_devolucion,
        es_operativa=es_operativa,
        devoluciones_fin=devoluciones_fin,
        aux=aux,
        tickets=tickets,
        tickets_venta=tickets_venta,
        semanal_eda_empresa=semanal_emp,
        semanal_eda_fisicas=semanal_fis,
        semanal_eda_web=semanal_web,
        panel_semanal_eda=panel_semanal,
        resumen_segmentos=resumen_formateado,
    )


def analizar_ubicaciones_y_madurez(vista: VistaEDA) -> dict[str, Any]:
    """Calcula antigüedad, días activos, ventas acumuladas y ficha por ubicación operativa (4.1)."""
    df_eda = vista.df_eda
    fecha_corte = vista.fecha_eda.max()
    actividad = (
        df_eda[vista.es_operativa]
        .assign(_fecha=vista.fecha_eda[vista.es_operativa])
        .groupby("location_name")["_fecha"]
        .agg(primera_venta="min", ultima_venta="max", dias_con_ventas="nunique")
    )
    tickets_ub = vista.tickets_venta.groupby("ubicacion").size()
    venta_ub = df_eda[vista.es_operativa].groupby("location_name")["net_sales"].sum()

    ficha_tiendas = pd.DataFrame({
        "Primera fecha registrada": actividad["primera_venta"].dt.date,
        "Historial observado (meses)": ((fecha_corte - actividad["primera_venta"]).dt.days / 30.44).round(0).astype(int),
        "Días con registros": actividad["dias_con_ventas"],
        "Tickets por día con registros": (tickets_ub.reindex(actividad.index) / actividad["dias_con_ventas"]).round(1),
        "Ventas netas (M USD)": (venta_ub / 1e6).round(2),
        "Ventas netas por día (USD)": (venta_ub / actividad["dias_con_ventas"]).round(0),
    }).sort_values("Primera fecha registrada")
    ficha_tiendas.index.name = "Ubicación"

    return {
        "ficha_tiendas": ficha_tiendas,
        "venta_ubicacion": venta_ub,
    }


def analizar_productos_y_rentabilidad(vista: VistaEDA) -> dict[str, Any]:
    """Calcula resumen por departamento, Pareto 80/20, márgenes y tramos de descuento (4.2)."""
    df_eda = vista.df_eda
    lineas_venta = df_eda[~vista.es_devolucion]
    con_costo = lineas_venta[lineas_venta["cogs"] > 0]

    def margen_pct(grupo_col: str) -> pd.Series:
        g = con_costo.groupby(grupo_col)[["margin", "net_sales"]].sum()
        return g["margin"] / g["net_sales"] * 100

    def descuento_pct(grupo_col: str) -> pd.Series:
        g = lineas_venta.groupby(grupo_col)[["discount_total", "gross_sales"]].sum()
        return g["discount_total"] / g["gross_sales"] * 100

    resumen_dept = pd.DataFrame({
        "Ventas netas (M USD)": df_eda.groupby("department")["net_sales"].sum() / 1e6,
        "Unidades vendidas (miles)": lineas_venta.groupby("department")["qty"].sum() / 1e3,
        "Precio neto por unidad (USD)": (
            lineas_venta.groupby("department")["net_sales"].sum() / lineas_venta.groupby("department")["qty"].sum()
        ),
        "Margen total (M USD)": df_eda.groupby("department")["margin"].sum() / 1e6,
        "Margen, líneas con costo (%)": margen_pct("department"),
        "Descuento sobre venta bruta (%)": descuento_pct("department"),
    }).loc[DEPARTAMENTOS_MERCANCIA]
    resumen_dept.index.name = "Departamento"

    es_joyeria = df_eda["department"] == "Jewelry"
    venta_sub_tot = df_eda.groupby("subclass1")["net_sales"].sum().sort_values()
    venta_subclase = venta_sub_tot.tail(12)
    peso_top12_subclase = float(venta_subclase.sum() / venta_sub_tot.sum() * 100)

    venta_clase_j = df_eda[es_joyeria].groupby("class")["net_sales"].sum()
    clases_top7 = venta_clase_j.nlargest(7).index
    peso_top7_clase = float(venta_clase_j.loc[clases_top7].sum() / venta_clase_j.sum() * 100)
    margen_clase = margen_pct("class").reindex(clases_top7).sort_values()

    margen_marca_tot = df_eda.groupby("brand")["margin"].sum()
    margen_marca = margen_marca_tot.nlargest(12).sort_values()
    peso_top12_marca = float(margen_marca.sum() / margen_marca_tot[margen_marca_tot > 0].sum() * 100)
    margen_marca_pct = margen_pct("brand").reindex(margen_marca.index)

    filas_pareto = []
    for col_p, etiq_p, met_p in [
        ("subclass1", "Subclase (ventas netas)", "net_sales"),
        ("class", "Clase (ventas netas)", "net_sales"),
        ("brand", "Marca (ventas netas)", "net_sales"),
        ("brand", "Marca (margen registrado)", "margin"),
    ]:
        serie_p = df_eda.groupby(col_p)[met_p].sum().sort_values(ascending=False)
        serie_pos = serie_p[serie_p > 0]
        acum_p = serie_pos.cumsum() / serie_pos.sum() * 100
        n_80 = int((acum_p < 80).sum() + 1)
        filas_pareto.append({
            "Dimensión": etiq_p,
            "Categorías activas": len(serie_pos),
            "Categorías para el 80% (Pareto)": f"{n_80} ({n_80 / len(serie_pos) * 100:.1f}%)",
            "Acumulado exacto (%)": round(float(acum_p.iloc[n_80 - 1]), 1),
        })
    resumen_pareto = pd.DataFrame(filas_pareto).set_index("Dimensión")

    con_bruta = lineas_venta[lineas_venta["gross_sales"] > 0]
    profundidad = con_bruta["discount_total"] / con_bruta["gross_sales"] * 100
    tramos = pd.cut(
        profundidad,
        bins=[-np.inf, 0, 10, 20, 30, np.inf],
        labels=["Sin descuento", "Hasta 10%", "10% a 20%", "20% a 30%", "Más de 30%"],
    )
    por_tramo = con_bruta.groupby(tramos, observed=True).agg(lineas=("line_id", "size"), venta=("net_sales", "sum"))
    por_tramo["% de líneas"] = por_tramo["lineas"] / por_tramo["lineas"].sum() * 100
    por_tramo["% de venta neta"] = por_tramo["venta"] / por_tramo["venta"].sum() * 100
    costo_tramo = (
        con_bruta[con_bruta["cogs"] > 0]
        .groupby(tramos[con_bruta["cogs"] > 0], observed=True)[["margin", "net_sales"]]
        .sum()
    )
    por_tramo["Margen (%)"] = costo_tramo["margin"] / costo_tramo["net_sales"] * 100

    return {
        "resumen_departamento": resumen_dept,
        "venta_subclase": venta_subclase,
        "peso_top12_subclase": peso_top12_subclase,
        "margen_clase": margen_clase,
        "peso_top7_clase": peso_top7_clase,
        "margen_marca": margen_marca,
        "margen_marca_pct": margen_marca_pct,
        "peso_top12_marca": peso_top12_marca,
        "por_tramo": por_tramo,
        "muestra_desc": con_bruta.sample(n=5_000, random_state=42),
        "resumen_pareto": resumen_pareto,
    }


def _agrupar_motivo(motivo: str) -> str:
    texto = motivo.lower()
    reglas = [
        ("warranty", "Garantía"),
        ("damage", "Dañado o defectuoso"),
        ("defect", "Dañado o defectuoso"),
        ("quality", "Dañado o defectuoso"),
        ("size", "Cambio de talla"),
        ("fit", "Cambio de talla"),
        ("mind", "Cambio de opinión"),
        ("not as exp", "No era lo esperado"),
        ("gift", "Devolución de regalo"),
        ("style", "Cambio de estilo o color"),
        ("color", "Cambio de estilo o color"),
        ("discount", "Ajuste de precio o impuesto"),
        ("price", "Ajuste de precio o impuesto"),
        ("tax", "Ajuste de precio o impuesto"),
        ("lost", "Extravío o artículo incorrecto"),
        ("incorrect item", "Extravío o artículo incorrecto"),
        ("wrong item", "Extravío o artículo incorrecto"),
        ("no especificado", "No especificado"),
    ]
    return next((grupo for clave, grupo in reglas if clave in texto), "Otros motivos")


def analizar_devoluciones(vista: VistaEDA) -> dict[str, Any]:
    """Calcula balance, canal de procesamiento, estacionalidad semanal y perfil de devoluciones (4.3)."""
    df_eda = vista.df_eda
    aux = vista.aux
    es_dev = vista.es_devolucion

    balance = pd.DataFrame({
        "Líneas": es_dev.map({False: "Venta", True: "Devolución"}).value_counts(),
        "% de líneas": es_dev.map({False: "Venta", True: "Devolución"}).value_counts(normalize=True) * 100,
    })

    dev_canal = (
        aux.assign(canal=aux["es_web"].map({True: "Canal web", False: "Tienda física"}), es_devolucion=es_dev)
        .groupby("canal")
        .agg(
            devuelto=("devuelto", "sum"),
            venta_bruta=("venta_bruta", "sum"),
            lineas_devolucion=("es_devolucion", "sum"),
            lineas=("es_devolucion", "size"),
        )
    )
    tabla_canal = pd.DataFrame({
        "Importe devuelto (M USD)": dev_canal["devuelto"] / 1e6,
        "Tasa en importe (%)": dev_canal["devuelto"] / dev_canal["venta_bruta"] * 100,
        "Proporción de líneas (%)": dev_canal["lineas_devolucion"] / dev_canal["lineas"] * 100,
    })

    origen_web = df_eda[es_dev & (df_eda["orig_location_name"] == "Web Warehouse")]
    texto_origen_web = (
        f"Devoluciones de compras web procesadas en una tienda física: {(~origen_web['is_web']).mean() * 100:.1f}% "
        f"de {len(origen_web):,} líneas con origen web registrado"
    )

    sem_dev = (
        aux.assign(es_dev=es_dev)
        .groupby("semana_minorista")
        .agg(
            devuelto=("devuelto", "sum"),
            venta_bruta=("venta_bruta", "sum"),
            lineas_dev=("es_dev", "sum"),
            lineas=("es_dev", "size"),
        )
        .loc[1:52]
    )
    sem_dev["tasa_importe"] = sem_dev["devuelto"] / sem_dev["venta_bruta"] * 100
    sem_dev["tasa_lineas"] = sem_dev["lineas_dev"] / sem_dev["lineas"] * 100

    es_tf = df_eda["location_name"].isin(TIENDAS_FISICAS)
    tf_dev = aux[es_tf].assign(origen_web=(df_eda.loc[es_tf, "orig_location_name"] == "Web Warehouse"))
    tf_dev["dev_web"] = np.where(tf_dev["origen_web"], tf_dev["devuelto"], 0.0)
    tf_dev["dev_tienda"] = tf_dev["devuelto"] - tf_dev["dev_web"]
    por_tienda = tf_dev.groupby("ubicacion")[["venta_bruta", "devuelto", "dev_tienda", "dev_web"]].sum()
    por_tienda = por_tienda[por_tienda["venta_bruta"] >= 1e6].copy()
    por_tienda["tasa_total"] = por_tienda["devuelto"] / por_tienda["venta_bruta"] * 100
    por_tienda["tasa_tienda"] = por_tienda["dev_tienda"] / por_tienda["venta_bruta"] * 100
    por_tienda["tasa_web"] = por_tienda["dev_web"] / por_tienda["venta_bruta"] * 100
    por_tienda["pct_origen_web"] = por_tienda["dev_web"] / por_tienda["devuelto"] * 100
    por_tienda = por_tienda.sort_values("tasa_total")

    lineas_dev = df_eda[es_dev]
    rezago_analisis = vista.devoluciones_fin["return_lag_days_analisis"].dropna()
    motivos = lineas_dev["return_reason"].map(_agrupar_motivo).value_counts(normalize=True).sort_values() * 100

    es_joyeria = df_eda["department"] == "Jewelry"
    por_clase = aux[es_joyeria].assign(clase=df_eda.loc[es_joyeria, "class"]).groupby("clase")[["devuelto", "venta_bruta"]].sum()
    por_clase = por_clase[por_clase["venta_bruta"] >= 1e6]
    tasa_clase = (por_clase["devuelto"] / por_clase["venta_bruta"] * 100).sort_values()

    rangos = pd.cut(
        df_eda["net_sales"].abs(),
        bins=[0, 25, 50, 100, 200, 400, 800, np.inf],
        labels=["Hasta $25", "$25-50", "$50-100", "$100-200", "$200-400", "$400-800", "Más de $800"],
    )
    tasa_rango = es_dev.groupby(rangos, observed=True).mean() * 100
    canal_proc = df_eda["is_web"].map({False: "Tienda física", True: "Canal web"})
    tasa_rango_canal = es_dev.groupby([rangos, canal_proc], observed=True).mean().unstack() * 100

    return {
        "balance": balance,
        "tabla_canal": tabla_canal,
        "texto_origen_web": texto_origen_web,
        "sem_dev": sem_dev,
        "tasa_enero_imp": float(sem_dev.loc[1:5, "devuelto"].sum() / sem_dev.loc[1:5, "venta_bruta"].sum() * 100),
        "tasa_resto_imp": float(sem_dev.loc[6:52, "devuelto"].sum() / sem_dev.loc[6:52, "venta_bruta"].sum() * 100),
        "tasa_enero_lin": float(sem_dev.loc[1:5, "lineas_dev"].sum() / sem_dev.loc[1:5, "lineas"].sum() * 100),
        "tasa_resto_lin": float(sem_dev.loc[6:52, "lineas_dev"].sum() / sem_dev.loc[6:52, "lineas"].sum() * 100),
        "por_tienda_dev": por_tienda,
        "rezago_analisis": rezago_analisis,
        "motivos": motivos,
        "tasa_clase": tasa_clase,
        "tasa_global": float(aux["devuelto"].sum() / aux["venta_bruta"].sum() * 100),
        "tasa_rango": tasa_rango,
        "tasa_rango_canal": tasa_rango_canal,
        "sin_rezago_n": int(lineas_dev["return_lag_days"].isna().sum()),
        "sin_rezago_pct": float(lineas_dev["return_lag_days"].isna().mean() * 100),
    }


def analizar_clientes_y_geografia(vista: VistaEDA) -> dict[str, Any]:
    """Calcula recurrencia en vista temporal sin CLIENTE_ANONIMO y geografía web por ZIP (4.4)."""
    df_eda = vista.df_eda
    es_anonimo = df_eda["customer_id"] == "CLIENTE_ANONIMO"
    pct_filas_excl = float(es_anonimo.mean() * 100)
    pct_ventas_excl = float(df_eda.loc[es_anonimo, "net_sales"].sum() / vista.ventas_netas_eda * 100)

    tickets_ident = vista.tickets_venta[vista.tickets_venta["cliente"] != "CLIENTE_ANONIMO"]
    clientes = tickets_ident.groupby("cliente").agg(compras=("importe", "size"), gasto=("importe", "sum"))

    frecuencia = pd.cut(clientes["compras"], bins=[0, 1, 2, 5, np.inf], labels=["1", "2", "3 a 5", "6 o más"])
    resumen_frec = clientes.groupby(frecuencia, observed=True).agg(clientes=("compras", "size"), gasto=("gasto", "sum"))
    resumen_frec["% de clientes"] = resumen_frec["clientes"] / resumen_frec["clientes"].sum() * 100
    resumen_frec["% de la venta"] = resumen_frec["gasto"] / resumen_frec["gasto"].sum() * 100
    resumen_frec["Gasto promedio por cliente (USD)"] = resumen_frec["gasto"] / resumen_frec["clientes"]

    envios_web = df_eda.loc[df_eda["is_web"] & ~vista.es_devolucion, ["ship_to_postal", "net_sales"]]
    zip5 = envios_web["ship_to_postal"].str.extract(r"^(\d{5})(?:-\d{4})?$")[0]
    venta_zip = envios_web.groupby(zip5)["net_sales"].sum()
    top_zip = venta_zip.nlargest(15).sort_values()
    venta_region = envios_web.groupby(zip5.str[0])["net_sales"].sum()
    cuota_region_dig = venta_region / venta_region.sum() * 100

    tabla_clientes = resumen_frec[["clientes", "% de clientes", "% de la venta", "Gasto promedio por cliente (USD)"]].rename(
        columns={
            "clientes": "Clientes identificados",
            "% de la venta": "% del importe de tickets sin devoluciones",
            "Gasto promedio por cliente (USD)": "Importe medio de tickets sin devoluciones por cliente (USD)",
        }
    )

    return {
        "pct_filas_excluidas": pct_filas_excl,
        "pct_ventas_excluidas": pct_ventas_excl,
        "n_clientes": int(len(clientes)),
        "pct_recurrentes": float((clientes["compras"] > 1).mean() * 100),
        "resumen_frecuencia": resumen_frec,
        "tabla_clientes": tabla_clientes,
        "cuota_region_dig": cuota_region_dig,
        "top_zip": top_zip,
        "pct_zip_valido": float(zip5.notna().mean() * 100),
        "zips_distintos": int(zip5.nunique()),
        "peso_top15_zip": float(top_zip.sum() / venta_zip.sum() * 100),
    }


def calcular_cifras_control_y_calendario(vista: VistaEDA) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calcula el contraste anual contra cifras de control y la correspondencia de mes 4-5-4 (4.5)."""
    aux = vista.aux
    df_eda = vista.df_eda
    fecha_eda = vista.fecha_eda

    tabla_control = pd.DataFrame({
        "Referencia (M USD)": CIFRAS_CONTROL,
        "Año calendario (M USD)": aux.groupby("anio")["venta_neta"].sum() / 1e6,
        "Año minorista 4-5-4 (M USD)": aux.groupby("anio_minorista")["venta_neta"].sum() / 1e6,
    })
    tabla_control["Diferencia calendario"] = tabla_control["Año calendario (M USD)"] - tabla_control["Referencia (M USD)"]
    tabla_control["Diferencia minorista"] = tabla_control["Año minorista 4-5-4 (M USD)"] - tabla_control["Referencia (M USD)"]
    tabla_control.index.name = "Año"

    correspondencia_mes = pd.DataFrame({
        "Mes minorista": sorted(df_eda["retail_month"].unique()),
        "Trimestre minorista": [int(df_eda.loc[df_eda["retail_month"] == m, "retail_quarter"].mode().iloc[0]) for m in range(1, 13)],
        "Mes calendario dominante": [int(fecha_eda[df_eda["retail_month"] == m].dt.month.mode().iloc[0]) for m in range(1, 13)],
        "% de líneas en ese mes": [
            f"{(fecha_eda[df_eda['retail_month'] == m].dt.month == fecha_eda[df_eda['retail_month'] == m].dt.month.mode().iloc[0]).mean() * 100:.1f}%"
            for m in range(1, 13)
        ],
    }).set_index("Mes minorista").T
    return tabla_control, correspondencia_mes


def resumir_distribucion_objetivo_semanal(vista: VistaEDA) -> pd.DataFrame:
    """Resume estadísticos de posición, dispersión y asimetría de venta_neta semanal (4.6)."""
    def resumir_serie(s: pd.Series, nombre: str) -> dict[str, Any]:
        s = s.dropna()
        return {
            "Ámbito semanal": nombre,
            "Observaciones": int(len(s)),
            "Media (USD)": s.mean(),
            "Desv. est. (USD)": s.std(),
            "Mínimo (USD)": s.min(),
            "p25 (USD)": s.quantile(0.25),
            "Mediana (USD)": s.median(),
            "p75 (USD)": s.quantile(0.75),
            "p90 (USD)": s.quantile(0.90),
            "Máximo (USD)": s.max(),
            "Asimetría": s.skew(),
        }

    return pd.DataFrame([
        resumir_serie(vista.semanal_eda_empresa["venta_neta"], "Total empresa (416 semanas)"),
        resumir_serie(vista.semanal_eda_web["venta_neta"], "Canal web (Web Warehouse)"),
        resumir_serie(vista.semanal_eda_fisicas["venta_neta"], "Tiendas físicas agregadas (12 sedes 2018-2025)"),
        resumir_serie(vista.panel_semanal_eda["venta_neta"], "Panel ubicación-semana operativo (todas las sedes)"),
    ]).set_index("Ámbito semanal")


def calcular_dinamica_mensual_y_semanal(vista: VistaEDA) -> dict[str, Any]:
    """Calcula serie mensual, cuotas mensuales, ventas por semana minorista 1-53 y pico semanal (4.7)."""
    aux = vista.aux
    aux_comp = aux[aux["anio"].isin(ANIOS_COMPLETOS)]

    periodo = vista.fecha_eda.dt.to_period("M")
    venta_mensual = vista.df_eda["net_sales"].groupby(periodo).sum()
    venta_mensual.index = venta_mensual.index.to_timestamp()

    venta_mes_anio = aux_comp.pivot_table(index="mes", columns="anio", values="venta_neta", aggfunc="sum")
    cuota_mensual = venta_mes_anio / venta_mes_anio.sum() * 100

    resumen_estacional = pd.DataFrame({
        "Participación media (%)": cuota_mensual.mean(axis=1),
        "Mínimo (%)": cuota_mensual.min(axis=1),
        "Máximo (%)": cuota_mensual.max(axis=1),
    })
    resumen_estacional.index = MESES_ES

    venta_semanal = aux.pivot_table(
        index="semana_minorista", columns="anio_minorista", values="venta_neta", aggfunc="sum"
    )
    dias_sem52_2025 = int(
        vista.fecha_eda[(aux["anio_minorista"] == 2025) & (aux["semana_minorista"] == 52)].dt.date.nunique()
    )
    pico_semanal = pd.DataFrame({
        "Semanas de mayor venta": {
            a: ", ".join(map(str, venta_semanal[a].nlargest(5).index.sort_values())) for a in ANIOS_COMPLETOS
        },
        "Peso de las 5 semanas en el año (%)": {
            a: venta_semanal[a].nlargest(5).sum() / venta_semanal[a].sum() * 100 for a in ANIOS_COMPLETOS
        },
        "Cuarto trimestre sobre el año (%)": {
            a: venta_semanal.loc[40:, a].sum() / venta_semanal[a].sum() * 100 for a in ANIOS_COMPLETOS
        },
    })
    pico_semanal.index.name = "Año minorista"

    return {
        "venta_mensual": venta_mensual,
        "cuota_mensual": cuota_mensual,
        "resumen_estacional": resumen_estacional.round(1).T,
        "venta_semanal": venta_semanal,
        "dias_sem52_2025": dias_sem52_2025,
        "pico_semanal": pico_semanal,
    }


def _calcular_ive_quarter(df_aux_sub: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    sq = df_aux_sub.groupby(["anio", "trimestre"])["venta_neta"].sum().sort_index()
    p4 = sq.rolling(4, center=True).mean()
    pc = (p4 + p4.shift(-1)) / 2.0
    ib = (sq / pc).dropna().groupby(level="trimestre").mean()
    return ib * (4.0 / ib.sum()), sq


def calcular_ive_y_horizontes(vista: VistaEDA) -> dict[str, Any]:
    """Calcula el IVE trimestral por canal, desestacionalización, dispersión anual y CV % (4.7)."""
    aux_comp = vista.aux[vista.aux["anio"].isin(ANIOS_COMPLETOS)]
    ive_q, serie_q_emp = _calcular_ive_quarter(aux_comp)
    serie_q_desest = serie_q_emp / serie_q_emp.index.get_level_values("trimestre").map(ive_q)
    ive_web, _ = _calcular_ive_quarter(aux_comp[aux_comp["ubicacion"] == "Web Warehouse"])
    ive_fis, _ = _calcular_ive_quarter(aux_comp[aux_comp["ubicacion"].isin(TIENDAS_FISICAS)])

    tabla_ive_q = pd.DataFrame({
        "IVE Empresa (suma=4)": ive_q,
        "IVE Web Warehouse (suma=4)": ive_web,
        "IVE Tiendas físicas (suma=4)": ive_fis,
        "Peso anual Empresa (%)": (
            serie_q_emp.groupby(level="trimestre").mean() / serie_q_emp.groupby(level="anio").sum().mean()
        ) * 100,
        "Media trimestral Empresa (M USD)": serie_q_emp.groupby(level="trimestre").mean() / 1e6,
    })
    tabla_ive_q.index = [f"Q{q}" for q in tabla_ive_q.index]

    emp_sem_df = vista.semanal_eda_empresa.dropna().copy()
    emp_sem_df["anio"] = emp_sem_df.index.year
    var_anual_emp = emp_sem_df.groupby("anio")["venta_neta"].agg(media="mean", desv="std")

    emp_rec = emp_sem_df.loc[emp_sem_df["anio"] >= 2021].copy()
    sem_m = emp_rec.groupby(emp_rec.index.isocalendar().week.astype(int))["venta_neta"].transform("mean")
    sem_desest = emp_rec["venta_neta"] / (sem_m / sem_m.mean())

    mes_ser = emp_rec["venta_neta"].resample("ME").sum()
    mes_m = mes_ser.groupby(mes_ser.index.month).transform("mean")
    mes_desest = mes_ser / (mes_m / mes_m.mean())

    q_ser = emp_rec["venta_neta"].resample("QE").sum()
    q_m = q_ser.groupby(q_ser.index.quarter).transform("mean")
    q_desest = q_ser / (q_m / q_m.mean())

    anio_ser = emp_rec["venta_neta"].resample("YE").sum()
    cv_horizontes = pd.Series({
        "Semanal (52 sem./año)": sem_desest.std() / sem_desest.mean() * 100,
        "Mensual (12 meses/año)": mes_desest.std() / mes_desest.mean() * 100,
        "Quarter (4 trim./año)": q_desest.std() / q_desest.mean() * 100,
        "Anual (total año)": anio_ser.std() / anio_ser.mean() * 100,
    })

    return {
        "tabla_ive_q": tabla_ive_q,
        "ive_q": ive_q,
        "serie_q_emp": serie_q_emp,
        "serie_q_desest": serie_q_desest,
        "var_anual_emp": var_anual_emp,
        "cv_horizontes": cv_horizontes,
    }


def calcular_interanual_y_descomposicion(vista: VistaEDA) -> dict[str, Any]:
    """Calcula crecimiento interanual con ly_date_key, descomposición 2x52 y ACF/PACF (4.7)."""
    aux = vista.aux
    df_eda = vista.df_eda
    venta_anual_cal = aux.groupby("anio")["venta_neta"].sum()
    venta_anual_min = aux.groupby("anio_minorista")["venta_neta"].sum()

    venta_por_dk = df_eda.groupby("date_key")["net_sales"].sum()
    calendario_ly = (
        df_eda[["date_key", "ly_date_key"]]
        .assign(anio=vista.fecha_eda.dt.year)
        .drop_duplicates(subset=["date_key"])
    )
    calendario_ly["venta_actual"] = calendario_ly["date_key"].map(venta_por_dk).fillna(0.0)
    calendario_ly["venta_ly"] = calendario_ly["ly_date_key"].map(venta_por_dk)
    resumen_ly = (
        calendario_ly[calendario_ly["anio"] >= 2019]
        .groupby("anio")
        .agg(
            venta_actual_m=("venta_actual", lambda s: s.sum() / 1e6),
            venta_ly_m=("venta_ly", lambda s: s.sum() / 1e6),
            cobertura_ly_pct=("venta_ly", lambda s: s.notna().mean() * 100),
        )
    )
    resumen_ly["Variación ly_date_key (%)"] = (
        (resumen_ly["venta_actual_m"] - resumen_ly["venta_ly_m"]) / resumen_ly["venta_ly_m"] * 100
    )

    interanual = pd.DataFrame({
        "Año calendario (M USD)": venta_anual_cal / 1e6,
        "Variación calendario (%)": venta_anual_cal.pct_change() * 100,
        "Año minorista 4-5-4 (M USD)": venta_anual_min / 1e6,
        "Variación minorista (%)": venta_anual_min.pct_change() * 100,
        "Variación ly_date_key (%)": resumen_ly["Variación ly_date_key (%)"],
        "Fechas con par en ly_date_key (%)": resumen_ly["cobertura_ly_pct"],
    })
    interanual.index.name = "Año"

    serie_sem = vista.semanal_eda_empresa["venta_neta"].copy()
    n_sem = len(serie_sem)
    tendencia_ts = (
        serie_sem.rolling(52, center=True).mean().shift(-1)
        + serie_sem.rolling(52, center=True).mean()
    ) / 2.0
    sin_tendencia = serie_sem - tendencia_ts
    semana_idx = np.arange(n_sem) % 52
    est_base = sin_tendencia.groupby(semana_idx).mean()
    est_base = est_base - est_base.mean()
    estacional_ts = pd.Series(est_base.reindex(semana_idx).to_numpy(), index=serie_sem.index)
    residuo_ts = serie_sem - tendencia_ts - estacional_ts

    val_t = (~tendencia_ts.isna()) & (~residuo_ts.isna())
    fuerza_tendencia = max(0.0, 1.0 - np.var(residuo_ts[val_t], ddof=1) / np.var((serie_sem - estacional_ts)[val_t], ddof=1))
    fuerza_estacional = max(0.0, 1.0 - np.var(residuo_ts[val_t], ddof=1) / np.var((serie_sem - tendencia_ts)[val_t], ddof=1))

    vals_ts = serie_sem.to_numpy(dtype=float)
    cent = vals_ts - vals_ts.mean()
    denom = float(np.dot(cent, cent))
    max_lag = 56
    acf_vals = np.array([1.0] + [float(np.dot(cent[k:], cent[:-k]) / denom) for k in range(1, max_lag + 1)])

    pacf_vals = np.zeros(max_lag + 1)
    pacf_vals[0] = 1.0
    phi_prev = np.array([])
    for k in range(1, max_lag + 1):
        if k == 1:
            phi_curr = np.array([acf_vals[1]])
        else:
            num_k = acf_vals[k] - float(np.dot(phi_prev, acf_vals[1:k][::-1]))
            den_k = 1.0 - float(np.dot(phi_prev, acf_vals[1:k]))
            phi_k = num_k / den_k if abs(den_k) > 1e-12 else 0.0
            phi_curr = np.append(phi_prev - phi_k * phi_prev[::-1], phi_k)
        pacf_vals[k] = phi_curr[-1]
        phi_prev = phi_curr

    banda_ic = 1.96 / np.sqrt(n_sem)
    rezagos_clave = [
        (1, "Semana inmediata anterior"),
        (2, "Hace 2 semanas"),
        (4, "Hace 1 mes minorista (4 sem.)"),
        (13, "Hace 1 trimestre (13 sem.)"),
        (26, "Hace 1 semestre (26 sem.)"),
        (52, "Misma semana del año previo (52 sem.)"),
    ]
    resumen_acf_pacf = pd.DataFrame([
        {
            "Rezago (semanas)": f"t - {k}",
            "Significado operativo": desc,
            "ACF (r_k)": acf_vals[k],
            "PACF (phi_kk)": pacf_vals[k],
            "Significativo al 95% (|r| > IC)": "Sí" if abs(acf_vals[k]) > banda_ic else "No",
        }
        for k, desc in rezagos_clave
    ]).set_index("Rezago (semanas)")

    return {
        "interanual": interanual,
        "venta_anual_calendario": venta_anual_cal,
        "serie_semanal_ts": serie_sem,
        "tendencia_ts": tendencia_ts,
        "estacional_ts": estacional_ts,
        "residuo_ts": residuo_ts,
        "fuerza_tendencia": float(fuerza_tendencia),
        "fuerza_estacional": float(fuerza_estacional),
        "n_semanas_ts": n_sem,
        "banda_ic_95": float(banda_ic),
        "acf_vals": acf_vals,
        "pacf_vals": pacf_vals,
        "max_lag_ts": max_lag,
        "resumen_acf_pacf": resumen_acf_pacf,
    }


def analizar_bivariado_semanal(vista: VistaEDA) -> dict[str, Any]:
    """Calcula lag plots, correlaciones empresa vs mediana sedes maduras y resumen por campaña (4.8)."""
    emp_biv = vista.semanal_eda_empresa.copy()
    emp_biv["venta_semana_anterior"] = emp_biv["venta_neta"].shift(1)
    emp_biv["venta_hace_2_semanas"] = emp_biv["venta_neta"].shift(2)
    emp_biv["media_movil_4s"] = emp_biv["venta_neta"].shift(1).rolling(4).mean()
    emp_biv["venta_hace_52_semanas"] = emp_biv["venta_neta"].shift(52)

    m_biv = emp_biv.index.month
    d_biv = emp_biv.index.day
    bf = (m_biv == 11) & (d_biv >= 24) & (d_biv <= 30)
    pn = (m_biv == 12) & (d_biv >= 15) & (d_biv <= 24)
    cn = (m_biv == 12) & (d_biv >= 25)
    sv = (m_biv == 2) & (d_biv >= 10) & (d_biv <= 16)
    dm = (m_biv == 5) & (d_biv >= 7) & (d_biv <= 13)
    pe = (
        pd.Series(bf, index=emp_biv.index).shift(1, fill_value=False)
        | pd.Series(cn, index=emp_biv.index).shift(1, fill_value=False)
        | pd.Series(sv, index=emp_biv.index).shift(1, fill_value=False)
        | pd.Series(dm, index=emp_biv.index).shift(1, fill_value=False)
    )

    emp_biv["tipo_semana"] = np.select(
        [pn, cn, bf, dm, sv, pe],
        ["Previa Navidad", "Cierre Navidad", "Black Friday", "Día de la Madre", "San Valentín", "Post-evento"],
        default="Semana normal",
    )
    emp_biv["es_campana"] = emp_biv["tipo_semana"].ne("Semana normal")
    emp_biv["quarter_etq"] = "Q" + emp_biv.index.quarter.astype(str)

    biv_val = emp_biv.dropna(subset=["venta_neta", "venta_semana_anterior", "venta_hace_52_semanas", "media_movil_4s"]).copy()
    orden_tipos = ["Previa Navidad", "Cierre Navidad", "Black Friday", "Día de la Madre", "San Valentín", "Semana normal", "Post-evento"]

    cols_biv = ["venta_neta", "venta_semana_anterior", "venta_hace_2_semanas", "media_movil_4s", "venta_hace_52_semanas"]
    corr_emp_p = biv_val[cols_biv].corr(method="pearson")["venta_neta"].drop("venta_neta")
    corr_emp_s = biv_val[cols_biv].corr(method="spearman")["venta_neta"].drop("venta_neta")

    corrs_loc_p, corrs_loc_s = [], []
    for _, grp_b in vista.panel_semanal_eda.groupby("location_name"):
        s_b = grp_b.set_index("date")["venta_neta"].resample("W-SAT").sum(min_count=1).to_frame("venta_neta")
        s_b["venta_semana_anterior"] = s_b["venta_neta"].shift(1)
        s_b["venta_hace_2_semanas"] = s_b["venta_neta"].shift(2)
        s_b["media_movil_4s"] = s_b["venta_neta"].shift(1).rolling(4).mean()
        s_b["venta_hace_52_semanas"] = s_b["venta_neta"].shift(52)
        s_b = s_b.dropna(subset=cols_biv)
        if len(s_b) >= 100:
            corrs_loc_p.append(s_b[cols_biv].corr(method="pearson")["venta_neta"].drop("venta_neta"))
            corrs_loc_s.append(s_b[cols_biv].corr(method="spearman")["venta_neta"].drop("venta_neta"))

    tabla_corr_pred = pd.DataFrame({
        "Empresa Pearson": corr_emp_p,
        "Empresa Spearman": corr_emp_s,
        "Mediana sedes maduras Pearson": pd.concat(corrs_loc_p, axis=1).median(axis=1),
        "Mediana sedes maduras Spearman": pd.concat(corrs_loc_s, axis=1).median(axis=1),
    })

    resumen_tipo_sem = (
        biv_val.groupby("tipo_semana")["venta_neta"]
        .agg(Semanas="size", Media_USD="mean", Mediana_USD="median")
        .reindex(orden_tipos)
    )

    return {
        "biv_val": biv_val,
        "orden_tipos": orden_tipos,
        "tabla_corr_pred": tabla_corr_pred,
        "resumen_tipo_sem": resumen_tipo_sem,
    }
