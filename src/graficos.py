"""Funciones de visualización estandarizadas para limpieza, EDA y modelado."""

from typing import Any

import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
import seaborn as sns

from .config import (
    ANIOS_COMPLETOS,
    COLOR_ALERTA,
    COLOR_COSTO,
    COLOR_MARGEN,
    COLOR_NEUTRO,
    COLOR_NEUTRO_CLARO,
    COLOR_PRIMARIO,
    COLOR_WEB,
    COLORES_ANIO,
    ETIQUETAS_MODELADO_ES,
    ETIQUETAS_VARIABLES,
    MESES_ES,
    fmt_dolares,
    fmt_millones,
    fmt_porcentaje,
)


def _anotar_barras_horizontales(ax: Any, barras: Any, formato: str = "{:.1f}%") -> None:
    """Agrega etiquetas numéricas al final de barras horizontales si el ancho es positivo."""
    for p in barras.patches:
        ancho = p.get_width()
        if ancho > 0:
            ax.annotate(
                formato.format(ancho),
                (ancho + 1, p.get_y() + p.get_height() / 2),
                va="center",
                fontsize=9,
                color="#1f2937",
            )


def graficar_nulos_y_condicionales(df_nulos: pd.DataFrame, df_condicional: pd.DataFrame) -> None:
    """Visualiza el ranking de nulos por columna y los nulos condicionales por canal/tipo."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    sns.barplot(
        data=df_nulos.reset_index(), x="Porcentaje (%)", y="index",
        ax=axes[0], hue="index", palette="mako", legend=False,
    )
    axes[0].set_title("Valores faltantes por variable", fontsize=13, fontweight="bold", pad=10)
    axes[0].set_xlabel("Líneas con dato faltante (%)", fontsize=11)
    axes[0].set_ylabel("Variable", fontsize=11)
    axes[0].set_yticks(range(len(df_nulos)), [ETIQUETAS_VARIABLES.get(c, c) for c in df_nulos.index])
    axes[0].set_xlim(0, 115)
    _anotar_barras_horizontales(axes[0], axes[0])

    sns.barplot(
        data=df_condicional, x="% Nulos", y="Segmento Evaluado",
        hue="Variable", ax=axes[1], palette="Set2",
    )
    axes[1].set_title("Datos faltantes según canal y tipo de línea", fontsize=13, fontweight="bold", pad=10)
    axes[1].set_xlabel("Líneas con dato faltante (%)", fontsize=11)
    axes[1].set_ylabel("Segmento analizado", fontsize=11)
    axes[1].set_xlim(0, 115)
    leyenda = axes[1].legend(title="Variable", loc="upper right")
    for texto in leyenda.get_texts():
        texto.set_text(ETIQUETAS_VARIABLES.get(texto.get_text(), texto.get_text()))
    _anotar_barras_horizontales(axes[1], axes[1])

    plt.tight_layout()
    plt.show()


def graficar_ubicaciones_y_madurez(res_ub: dict[str, Any]) -> None:
    """Dibuja ventas netas acumuladas y meses observados frente al umbral de madurez (4.1)."""
    venta_ubicacion = res_ub["venta_ubicacion"]
    ficha_tiendas = res_ub["ficha_tiendas"]

    fig, axes = plt.subplots(1, 2, figsize=(17, 5.5), gridspec_kw={"width_ratios": [1.2, 1.0]})

    v_ord = venta_ubicacion.sort_values()
    colores_loc = [COLOR_WEB if u == "Web Warehouse" else COLOR_PRIMARIO for u in v_ord.index]
    b0 = axes[0].barh(v_ord.index, v_ord.values / 1e6, color=colores_loc)
    axes[0].bar_label(b0, fmt="$%.1fM", padding=4, fontsize=9)
    axes[0].set_xlim(0, v_ord.max() / 1e6 * 1.18)
    axes[0].set_title("Ventas netas acumuladas por ubicación operativa (2018-2025)", loc="left", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Ventas netas (millones de USD)")
    axes[0].grid(axis="y", visible=False)

    h_ord = ficha_tiendas["Historial observado (meses)"].sort_values()
    colores_h = [COLOR_MARGEN if m >= 48 else COLOR_NEUTRO_CLARO for m in h_ord.values]
    b1 = axes[1].barh(h_ord.index, h_ord.values, color=colores_h)
    axes[1].axvline(24, color=COLOR_ALERTA, linestyle="--", linewidth=1.2, label="Umbral mínimo (~24 meses / 100 sem. tras t-52)")
    axes[1].bar_label(b1, fmt="%d meses", padding=4, fontsize=9)
    axes[1].set_xlim(0, h_ord.max() * 1.22)
    axes[1].set_title("Historial observado por ubicación operativa", loc="left", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Meses desde la primera transacción hasta dic-2025")
    axes[1].grid(axis="y", visible=False)
    axes[1].legend(loc="lower right", fontsize=9)

    plt.tight_layout()
    plt.show()


def graficar_productos_panel_2x2(res_prod: dict[str, Any]) -> None:
    """Dibuja el panel 2x2 de subclases, margen por clase/marca y profundidad de descuento (4.2)."""
    venta_sub = res_prod["venta_subclase"]
    margen_clase = res_prod["margen_clase"]
    margen_marca = res_prod["margen_marca"]
    margen_marca_pct = res_prod["margen_marca_pct"]
    por_tramo = res_prod["por_tramo"]

    fig, axes = plt.subplots(2, 2, figsize=(17, 13))

    ax = axes[0, 0]
    barras = ax.barh(venta_sub.index, venta_sub.values, color=COLOR_PRIMARIO)
    ax.bar_label(barras, labels=[f"${v / 1e6:.1f}M" for v in venta_sub.values], padding=4, fontsize=9)
    ax.set_xlim(0, venta_sub.max() * 1.15)
    ax.xaxis.set_major_formatter(fmt_millones)
    ax.set_title(f"Ventas netas por subclase (12 principales: {res_prod['peso_top12_subclase']:.1f}% del total)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Ventas netas (USD)")
    ax.grid(axis="y", visible=False)

    ax = axes[0, 1]
    barras = ax.barh(margen_clase.index, margen_clase.values, color=COLOR_MARGEN)
    ax.bar_label(barras, fmt="%.1f%%", padding=4, fontsize=9)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title(f"Margen por clase de joyería (7 líderes: {res_prod['peso_top7_clase']:.1f}% de joyería)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Margen sobre venta neta, líneas con costo (%)")
    ax.grid(axis="y", visible=False)

    ax = axes[1, 0]
    barras = ax.barh(margen_marca.index, margen_marca.values, color=COLOR_MARGEN)
    ax.bar_label(
        barras,
        labels=[f"${v / 1e6:.1f}M ({p:.0f}% en ventas con costo)" for v, p in zip(margen_marca.values, margen_marca_pct.values)],
        padding=4, fontsize=9,
    )
    ax.set_xscale("log")
    ax.set_xlim(margen_marca.min() * 0.7, margen_marca.max() * 6)
    ax.xaxis.set_major_formatter(fmt_millones)
    ax.tick_params(axis="x", which="minor", labelbottom=False)
    ax.set_title(f"Margen registrado por marca (12 principales: {res_prod['peso_top12_marca']:.1f}% del margen)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Margen registrado (USD), escala logarítmica")
    ax.grid(axis="y", visible=False)

    ax = axes[1, 1]
    posiciones = np.arange(len(por_tramo))
    b1 = ax.bar(posiciones - 0.2, por_tramo["% de líneas"], width=0.4, color=COLOR_NEUTRO_CLARO, label="% de líneas de venta")
    b2 = ax.bar(posiciones + 0.2, por_tramo["% de venta neta"], width=0.4, color=COLOR_PRIMARIO, label="% de venta neta")
    ax.bar_label(b1, fmt="%.1f%%", padding=3, fontsize=9, color="#555555")
    ax.bar_label(b2, fmt="%.1f%%", padding=3, fontsize=9)
    ax.plot(posiciones, por_tramo["Margen (%)"], marker="D", markersize=7, linewidth=2, color=COLOR_MARGEN, label="Margen en ventas con costo (%)")
    for x, m in zip(posiciones, por_tramo["Margen (%)"]):
        ax.annotate(f"{m:.0f}%", (x, m), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, color=COLOR_MARGEN)
    ax.set_xticks(posiciones, por_tramo.index.astype(str))
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Profundidad de descuento: peso y margen de cada tramo", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Descuento sobre la venta bruta de la línea")
    ax.set_ylabel("Participación o margen (%)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")

    plt.tight_layout()
    plt.show()


def graficar_dispersion_descuentos(muestra_desc: pd.DataFrame) -> None:
    """Dibuja la relación entre descuento total y venta bruta sobre una muestra aleatoria (4.2)."""
    fig_desc, ax_desc = plt.subplots(figsize=(11.5, 5.2))
    ax_desc.scatter(
        muestra_desc["gross_sales"], muestra_desc["discount_total"],
        alpha=0.30, s=22, color=COLOR_PRIMARIO, edgecolors="none",
        label="Muestra de líneas de venta (n = 5,000)",
    )
    for pct_ref, x_fin in [(10, 4500), (15, 3600), (20, 3900), (30, 2650), (50, 1450)]:
        x_vals = np.array([0, x_fin])
        y_vals = x_vals * (pct_ref / 100.0)
        ax_desc.plot(x_vals, y_vals, color=COLOR_NEUTRO, linestyle="--", linewidth=0.9, alpha=0.65)
        ax_desc.annotate(f"{pct_ref}%", (x_fin, y_vals[1]), xytext=(4, 2), textcoords="offset points", fontsize=9, color=COLOR_NEUTRO, fontweight="bold")
    ax_desc.annotate(
        "Base sin descuento ($0 USD):\n68.2% de las líneas de venta", (2400, 0), xytext=(2400, 130),
        arrowprops=dict(arrowstyle="->", color=COLOR_ALERTA, lw=1.0), fontsize=9, color=COLOR_ALERTA, fontweight="bold",
    )
    ax_desc.xaxis.set_major_formatter(fmt_dolares)
    ax_desc.yaxis.set_major_formatter(fmt_dolares)
    ax_desc.set_title("Relación entre descuento total y venta bruta (muestra de líneas de venta)", loc="left", fontsize=13, fontweight="bold")
    ax_desc.set_xlabel("Venta bruta por línea (USD)")
    ax_desc.set_ylabel("Descuento total por línea (USD)")
    ax_desc.legend(loc="upper right", frameon=True)
    plt.tight_layout()
    plt.show()


def graficar_estacionalidad_y_tienda_devoluciones(res_dev: dict[str, Any]) -> None:
    """Dibuja la curva semanal de devoluciones (semanas 1-52) y la tasa apilada por tienda (4.3)."""
    sem_dev = res_dev["sem_dev"]
    por_tienda = res_dev["por_tienda_dev"]
    tasa_enero_imp = res_dev["tasa_enero_imp"]
    tasa_resto_imp = res_dev["tasa_resto_imp"]
    tasa_enero_lin = res_dev["tasa_enero_lin"]
    tasa_resto_lin = res_dev["tasa_resto_lin"]

    fig, axes = plt.subplots(1, 2, figsize=(17, 5.6), gridspec_kw={"width_ratios": [1.05, 1.05]})

    ax = axes[0]
    ax.axvspan(1, 5, color=COLOR_ALERTA, alpha=0.12, label="Pico post-navideño (semanas 1 a 5: enero)")
    ax.plot(sem_dev.index, sem_dev["tasa_importe"], color=COLOR_ALERTA, marker="o", markersize=4, linewidth=2.0, label="Tasa en importe (% de venta bruta)")
    ax.plot(sem_dev.index, sem_dev["tasa_lineas"], color=COLOR_PRIMARIO, marker="s", markersize=3.5, linewidth=1.8, linestyle="--", label="Proporción de líneas devueltas (%)")
    ax.axhline(tasa_resto_imp, color=COLOR_NEUTRO, linestyle=":", linewidth=1.2, label=f"Promedio semanas 6-52 en importe ({tasa_resto_imp:.1f}%)")
    ax.annotate(
        f"Semana 1: {sem_dev.loc[1, 'tasa_importe']:.1f}% en importe\n({sem_dev.loc[1, 'tasa_lineas']:.1f}% de las líneas)",
        (1, sem_dev.loc[1, "tasa_importe"]), xytext=(14, -4), textcoords="offset points", ha="left", va="top", fontsize=9, color=COLOR_ALERTA, fontweight="bold",
    )
    ax.annotate(
        f"Promedio semanas 1-5 (enero):\n{tasa_enero_imp:.1f}% en importe ({tasa_enero_lin:.1f}% de líneas)\nfrente a {tasa_resto_imp:.1f}% ({tasa_resto_lin:.1f}%) en semanas 6-52",
        (3, tasa_enero_imp), xytext=(8.5, 15.2), arrowprops=dict(arrowstyle="->", color=COLOR_PRIMARIO, lw=1.0),
        ha="left", va="center", fontsize=9, color=COLOR_PRIMARIO,
    )
    ax.set_xlim(0.5, 52.5)
    ax.set_ylim(0, sem_dev["tasa_importe"].max() * 1.16)
    ax.yaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Estacionalidad semanal de las devoluciones (semanas 1 a 52)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Semana minorista (calendario 4-5-4, acumulado 2018-2025)")
    ax.set_ylabel("Tasa de devolución (%)")
    ax.legend(loc="upper right", frameon=True)

    ax = axes[1]
    ax.barh(por_tienda.index, por_tienda["tasa_tienda"], color=COLOR_ALERTA, label="Compra original en tienda física")
    b_web = ax.barh(por_tienda.index, por_tienda["tasa_web"], left=por_tienda["tasa_tienda"], color=COLOR_WEB, label="Compra original en canal web")
    etiq_t = [f"{tot:.1f}% ({pw:.0f}% web)" for tot, pw in zip(por_tienda["tasa_total"], por_tienda["pct_origen_web"])]
    ax.bar_label(b_web, labels=etiq_t, padding=4, fontsize=9)
    ax.set_xlim(0, por_tienda["tasa_total"].max() * 1.26)
    ax.xaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Tasa de devolución en importe por tienda física y origen", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Devoluciones procesadas en tienda sobre su venta bruta (%)")
    ax.set_ylabel("Tienda física operativa (venta bruta >= $1M)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", frameon=True)

    plt.tight_layout()
    plt.show()


def graficar_perfil_devoluciones(res_dev: dict[str, Any]) -> None:
    """Dibuja el panel 2x2 de rezago, motivos, tasa por clase y rango de importe (4.3)."""
    rezago = res_dev["rezago_analisis"]
    motivos = res_dev["motivos"]
    tasa_clase = res_dev["tasa_clase"]
    tasa_rango = res_dev["tasa_rango"]
    tasa_rango_canal = res_dev["tasa_rango_canal"]

    fig, axes = plt.subplots(2, 2, figsize=(17, 12))

    ax = axes[0, 0]
    conteo_rez = rezago.round().astype(int).value_counts().reindex(range(0, 91), fill_value=0)
    colores_rez = [COLOR_NEUTRO if d in (0, 90) else COLOR_ALERTA for d in conteo_rez.index]
    ax.bar(conteo_rez.index, conteo_rez.values / len(rezago) * 100, color=colores_rez, width=1.0)
    for dia, texto in [(0, "Día 0: cero explícito"), (90, "90 días o más\n(vista analítica)")]:
        pct = conteo_rez[dia] / len(rezago) * 100
        ax.annotate(
            f"{pct:.1f}%\n{texto}", (dia, pct),
            xytext=(14 if dia == 0 else -14, -6), textcoords="offset points",
            ha="left" if dia == 0 else "right", va="top", fontsize=9,
        )
    ax.set_xlim(-2, 92)
    ax.yaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Días entre la venta y la devolución", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Rezago de la devolución (días)")
    ax.set_ylabel("Devoluciones con rezago informado (%)")

    ax = axes[0, 1]
    barras = ax.barh(motivos.index, motivos.values, color=COLOR_ALERTA)
    ax.bar_label(barras, fmt="%.1f%%", padding=4, fontsize=9)
    ax.set_xlim(0, motivos.max() * 1.15)
    ax.xaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Motivos de devolución agrupados", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Líneas de devolución (%)")
    ax.grid(axis="y", visible=False)

    ax = axes[1, 0]
    barras = ax.barh(tasa_clase.index, tasa_clase.values, color=COLOR_ALERTA)
    ax.bar_label(barras, fmt="%.1f%%", padding=4, fontsize=9)
    ax.axvline(res_dev["tasa_global"], color=COLOR_NEUTRO, linestyle="--", linewidth=1.2, label="Tasa global")
    ax.set_xlim(0, tasa_clase.max() * 1.15)
    ax.xaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Tasa de devolución en importe por clase de joyería", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Devoluciones sobre venta bruta (%)")
    ax.set_ylabel("Clase de joyería (venta bruta de al menos $1M)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")

    ax = axes[1, 1]
    pos_r = np.arange(len(tasa_rango))
    b_t = ax.bar(pos_r - 0.2, tasa_rango_canal["Tienda física"], width=0.38, color=COLOR_ALERTA, label="Procesada en tienda física")
    b_w = ax.bar(pos_r + 0.2, tasa_rango_canal["Canal web"], width=0.38, color=COLOR_WEB, label="Procesada en canal web")
    ax.plot(pos_r, tasa_rango.values, color=COLOR_PRIMARIO, marker="o", markersize=5, linewidth=1.8, linestyle="--", label="Total del tramo")
    ax.bar_label(b_t, fmt="%.1f%%", padding=3, fontsize=9)
    ax.bar_label(b_w, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_xticks(pos_r, tasa_rango.index.astype(str))
    ax.set_ylim(0, tasa_rango_canal["Tienda física"].max() * 1.18)
    ax.yaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Proporción de líneas devueltas según importe y canal", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Importe de la línea en valor absoluto (USD)")
    ax.set_ylabel("Líneas que son devolución (%)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", frameon=True)

    plt.tight_layout()
    plt.show()


def graficar_clientes_y_geografia(res_cli: dict[str, Any]) -> None:
    """Dibuja recurrencia de clientes, mapa postal de EE. UU. y mapa NYC top 15 ZIP (4.4)."""
    resumen_frec = res_cli["resumen_frecuencia"]
    cuota_region_dig = res_cli["cuota_region_dig"]
    top_zip = res_cli["top_zip"]

    fig, axes = plt.subplots(1, 3, figsize=(19, 6.5))

    ax = axes[0]
    posiciones = np.arange(len(resumen_frec))
    b1 = ax.bar(posiciones - 0.2, resumen_frec["% de clientes"], width=0.4, color=COLOR_NEUTRO_CLARO, label="% de clientes")
    b2 = ax.bar(posiciones + 0.2, resumen_frec["% de la venta"], width=0.4, color=COLOR_PRIMARIO, label="% del importe analizado")
    ax.bar_label(b1, fmt="%.1f%%", padding=3, fontsize=9, color="#555555")
    ax.bar_label(b2, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_xticks(posiciones, resumen_frec.index.astype(str))
    ax.set_ylim(0, resumen_frec[["% de clientes", "% de la venta"]].max().max() * 1.15)
    ax.yaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Clientes e importe de tickets sin devoluciones", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Tickets sin devoluciones por cliente identificado")
    ax.set_ylabel("Participación (%)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")

    ax = axes[1]
    us_lon = [
        -124.7, -124.0, -122.5, -120.5, -117.1, -114.6, -111.0, -108.2, -106.5, -104.0, -101.0, -99.1, -97.1, -97.0,
        -94.0, -91.0, -89.0, -88.0, -85.0, -83.0, -82.5, -81.0, -80.1, -80.5, -81.4, -78.5, -75.5, -76.0, -74.0, -72.0,
        -70.0, -70.7, -67.0, -67.8, -70.0, -71.5, -73.4, -75.0, -76.3, -79.0, -82.4, -83.5, -84.8, -87.5, -87.8, -84.5,
        -88.0, -90.5, -92.0, -95.2, -104.0, -117.0, -122.8, -124.7,
    ]
    us_lat = [
        48.4, 43.0, 37.8, 34.5, 32.5, 32.7, 31.3, 31.3, 31.8, 29.0, 29.8, 26.4, 25.9, 27.8, 29.7, 29.1, 30.2, 30.2,
        29.7, 29.1, 27.5, 25.2, 25.8, 28.5, 30.7, 33.9, 35.2, 37.0, 39.0, 41.0, 41.7, 43.1, 44.8, 47.1, 46.5, 45.0,
        45.0, 44.8, 43.6, 42.9, 43.0, 42.3, 45.8, 41.8, 45.1, 46.5, 48.2, 48.0, 46.8, 49.0, 49.0, 49.0, 49.0, 48.4,
    ]
    ax.fill(us_lon, us_lat, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.2, zorder=1)
    coords_region = {
        "0": (-71.2, 42.6, "0 · Noreste", 18, 16),
        "1": (-75.5, 41.8, "1 · NY, PA", -36, 26),
        "2": (-78.2, 36.8, "2 · Atl. medio", 22, -4),
        "3": (-83.2, 31.8, "3 · Sureste", 18, -16),
        "4": (-83.8, 40.3, "4 · Medio oeste E", -38, 14),
        "5": (-96.0, 45.5, "5 · Medio oeste N", 0, 16),
        "6": (-91.5, 39.0, "6 · Centro", -8, -22),
        "7": (-98.5, 32.2, "7 · Sur centro", 0, -22),
        "8": (-109.0, 39.2, "8 · Montaña", 0, 16),
        "9": (-120.2, 38.5, "9 · Pacífico", 18, -4),
    }
    for dig, pct in cuota_region_dig.items():
        lon, lat, etiq, dx, dy = coords_region[dig]
        es_p = dig in ("1", "9", "0")
        ax.scatter(lon, lat, s=pct * 42, color=COLOR_PRIMARIO if es_p else COLOR_WEB, alpha=0.82, edgecolors="white", linewidth=1.5, zorder=3)
        ax.annotate(
            f"{etiq}\n({pct:.1f}%)", xy=(lon, lat), xytext=(dx, dy), textcoords="offset points",
            ha="center", va="center", fontsize=9, fontweight="bold" if es_p else "normal",
            color="#1E293B", arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.6),
            bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.82), zorder=4,
        )
    ax.set_xlim(-128, -62)
    ax.set_ylim(23.5, 51.5)
    ax.set_title("Importe web por región de envío (ZIP válido)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Longitud (°O) · Burbujas según % del importe web")
    ax.set_ylabel("Latitud (°N)")

    ax = axes[2]
    manhattan_lon = [-74.018, -74.011, -73.978, -73.971, -73.942, -73.927, -73.910, -73.922, -73.934, -73.960, -73.993, -74.009, -74.018]
    manhattan_lat = [40.701, 40.705, 40.711, 40.742, 40.776, 40.808, 40.873, 40.878, 40.852, 40.810, 40.765, 40.725, 40.701]
    brooklyn_lon = [-74.042, -74.015, -74.000, -73.985, -73.968, -73.956, -73.938, -73.895, -73.885, -73.950, -74.035, -74.042]
    brooklyn_lat = [40.640, 40.675, 40.688, 40.703, 40.708, 40.738, 40.733, 40.710, 40.640, 40.610, 40.615, 40.640]
    ax.fill(manhattan_lon, manhattan_lat, facecolor="#F1F5F9", edgecolor="#94A3B8", linewidth=1.1, zorder=1)
    ax.fill(brooklyn_lon, brooklyn_lat, facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.1, zorder=1)
    ax.text(-73.952, 40.812, "MANHATTAN", fontsize=9, fontweight="bold", color="#64748B", ha="center")
    ax.text(-73.935, 40.642, "BROOKLYN", fontsize=9, fontweight="bold", color="#64748B", ha="center")
    coords_zip = {
        "10013": (-74.003, 40.720, "10013 SoHo", -50, -4),
        "11249": (-73.962, 40.716, "11249 Wburg.", -24, 24),
        "11215": (-73.982, 40.667, "11215 Park Slope", -8, -18),
        "11201": (-73.990, 40.694, "11201 Bklyn Hts.", -56, 4),
        "11238": (-73.963, 40.679, "11238 Prospect", 48, -12),
        "11222": (-73.951, 40.728, "11222 Greenpoint", 54, 14),
        "11211": (-73.951, 40.712, "11211", 42, 0),
        "11217": (-73.979, 40.682, "11217", -28, -12),
        "10024": (-73.975, 40.786, "10024", -44, 2),
        "11205": (-73.966, 40.694, "11205", 42, 2),
        "11231": (-74.002, 40.678, "11231", -44, 2),
        "10025": (-73.967, 40.798, "10025", -44, 6),
        "10023": (-73.982, 40.776, "10023", -44, -4),
        "10011": (-74.000, 40.742, "10011", -44, 2),
        "11216": (-73.949, 40.681, "11216", 42, -1),
    }
    for z, val in top_zip.items():
        lon, lat, nombre_z, dx, dy = coords_zip[z]
        es_top2 = z in ("10013", "11249")
        monto_z = f"${val / 1e6:.1f}M" if val >= 1e6 else f"${val / 1e3:,.0f}k"
        ax.scatter(lon, lat, s=(val / 1e6) * 165, color=COLOR_PRIMARIO if es_top2 else COLOR_WEB, alpha=0.82, edgecolors="white", linewidth=1.3, zorder=3)
        ax.annotate(
            f"{nombre_z} ({monto_z})", xy=(lon, lat), xytext=(dx, dy), textcoords="offset points",
            ha="center", va="center", fontsize=9, fontweight="bold" if es_top2 else "normal",
            color="#1E293B", arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.6),
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.82), zorder=4,
        )
    ax.set_xlim(-74.075, -73.860)
    ax.set_ylim(40.625, 40.835)
    ax.xaxis.set_major_locator(plt.MultipleLocator(0.05))
    ax.set_title("Códigos postales con mayor importe web (NYC)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Longitud (°O) · Los 15 principales están en Nueva York")
    ax.set_ylabel("Latitud (°N)")

    plt.tight_layout()
    plt.show()


def graficar_distribucion_objetivo_semanal(semanal_empresa: pd.Series, semanal_fisicas: pd.Series) -> None:
    """Dibuja boxplot + histograma KDE del objetivo semanal para Total empresa y Tiendas físicas (4.6)."""
    def _panel(ax_box: Any, ax_hist: Any, serie: pd.Series, titulo: str, color_hist: str) -> None:
        s = serie.dropna()
        sns.boxplot(
            x=s, ax=ax_box, showmeans=True, color=color_hist,
            meanprops={"marker": "D", "markerfacecolor": COLOR_COSTO, "markeredgecolor": "#111827", "markersize": 6},
        )
        ax_box.set(xlabel="")
        ax_box.set_title(titulo, loc="left", fontsize=12, fontweight="bold")
        ax_box.tick_params(labelbottom=False)
        sns.histplot(s, kde=True, bins=26, ax=ax_hist, color=color_hist, alpha=0.65)
        media_val, med_val = s.mean(), s.median()
        ax_hist.axvline(media_val, color=COLOR_COSTO, linestyle="--", linewidth=1.8, label=f"Media: ${media_val:,.0f}")
        ax_hist.axvline(med_val, color="#0F172A", linestyle="-", linewidth=1.8, label=f"Mediana: ${med_val:,.0f}")
        ax_hist.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x / 1e3:,.0f}k" if abs(x) < 1e6 else f"${x / 1e6:.1f}M"))
        ax_hist.set_xlabel("Ventas netas semanales (USD)")
        ax_hist.set_ylabel("Frecuencia (semanas)")
        ax_hist.legend(loc="upper right", fontsize=9)

    fig = plt.figure(figsize=(16, 6.2))
    gs = fig.add_gridspec(2, 2, height_ratios=(0.24, 0.76), hspace=0.08, wspace=0.18)
    ax_b1 = fig.add_subplot(gs[0, 0])
    ax_h1 = fig.add_subplot(gs[1, 0], sharex=ax_b1)
    ax_b2 = fig.add_subplot(gs[0, 1])
    ax_h2 = fig.add_subplot(gs[1, 1], sharex=ax_b2)

    _panel(ax_b1, ax_h1, semanal_empresa, "Total empresa: distribución semanal (2018-2025)", COLOR_PRIMARIO)
    _panel(ax_b2, ax_h2, semanal_fisicas, "Tiendas físicas agregadas: distribución semanal (2018-2025)", COLOR_MARGEN)
    plt.show()


def graficar_serie_y_estacionalidad_mensual(venta_mensual: pd.Series, cuota_mensual: pd.DataFrame) -> None:
    """Dibuja la serie mensual y la participación estacional con la paleta COLORES_ANIO (4.7)."""
    fig, axes = plt.subplots(1, 2, figsize=(17, 5.5), gridspec_kw={"width_ratios": [1.2, 1.0]})

    ax = axes[0]
    ax.plot(venta_mensual.index, venta_mensual.values, marker="o", markersize=3.0, linewidth=1.8, color=COLOR_PRIMARIO)
    for anio in venta_mensual.index.year.unique():
        ax.axvspan(pd.Timestamp(anio, 11, 1), pd.Timestamp(anio, 12, 31), color=COLOR_COSTO, alpha=0.10, linewidth=0)
    ax.set_xlim(venta_mensual.index.min() - pd.Timedelta(days=20), venta_mensual.index.max() + pd.Timedelta(days=20))
    ax.set_ylim(0, venta_mensual.max() * 1.12)
    ax.yaxis.set_major_formatter(fmt_millones)
    ax.set_title("Ventas netas por mes calendario (2018-2025)", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Mes calendario (franjas sombreadas: nov-dic)")
    ax.set_ylabel("Ventas netas (USD)")

    ax = axes[1]
    for anio in ANIOS_COMPLETOS:
        ax.plot(range(1, 13), cuota_mensual[anio], marker="o", markersize=3.5, linewidth=2.3 if anio == 2025 else 1.6, color=COLORES_ANIO[anio], label=str(anio))
    ax.axhline(100 / 12, color="#334155", linestyle="--", linewidth=1.2, label="Reparto uniforme (8.3%)")
    ax.set_xticks(range(1, 13), MESES_ES)
    ax.set_ylim(0, cuota_mensual.max().max() * 1.12)
    ax.yaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Participación de cada mes en la venta neta anual", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Mes calendario")
    ax.set_ylabel("Participación en el año (%)")
    ax.legend(ncol=3, loc="upper left", fontsize=9)

    plt.tight_layout()
    plt.show()


def graficar_ventas_semana_minorista(venta_semanal: pd.DataFrame) -> None:
    """Dibuja las ventas netas por semana minorista 4-5-4 entre 2018 y 2025 con COLORES_ANIO (4.7)."""
    fig, ax = plt.subplots(figsize=(16, 6.0))
    ax.axvspan(39.5, 53.5, color=COLOR_NEUTRO_CLARO, alpha=0.14, linewidth=0)
    for anio in ANIOS_COMPLETOS:
        serie = venta_semanal[anio].dropna()
        ax.plot(serie.index, serie.values, linewidth=2.3 if anio == 2025 else 1.6, color=COLORES_ANIO[anio], label=str(anio))
    semana_pico = venta_semanal[2025].idxmax()
    ax.annotate(
        f"Semana {semana_pico} de 2025: ${venta_semanal[2025].max() / 1e6:.1f}M",
        (semana_pico, venta_semanal[2025].max()), xytext=(-12, 0), textcoords="offset points", ha="right", va="center", fontsize=9,
    )
    ax.text(39.8, venta_semanal.max().max() * 1.06, "Cuarto trimestre minorista", fontsize=9, color="#475569", va="center")
    ax.set_xlim(1, 53)
    ax.set_ylim(0, venta_semanal.max().max() * 1.12)
    ax.set_xticks(range(1, 54, 4))
    ax.yaxis.set_major_formatter(fmt_millones)
    ax.set_title("Ventas netas por semana minorista y año (2018-2025)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Semana minorista (calendario 4-5-4)")
    ax.set_ylabel("Ventas netas (USD)")
    ax.legend(title="Año minorista", ncol=4, loc="upper left")
    plt.tight_layout()
    plt.show()


def graficar_ive_y_horizontes(res_ive: dict[str, Any]) -> None:
    """Dibuja el panel 2x2 de IVE trimestral, serie desestacionalizada, dispersión anual y CV % (4.7)."""
    ive_q = res_ive["ive_q"]
    serie_q_emp = res_ive["serie_q_emp"]
    serie_q_desest = res_ive["serie_q_desest"]
    var_anual_emp = res_ive["var_anual_emp"]
    cv_horizontes = res_ive["cv_horizontes"]

    fig, axes = plt.subplots(2, 2, figsize=(16.5, 9.5))

    ax = axes[0, 0]
    colores_ive = [COLOR_COSTO if v == ive_q.max() else COLOR_WEB for v in ive_q.values]
    b_ive = ax.bar([f"Q{q}" for q in ive_q.index], ive_q.values, color=colores_ive, width=0.55)
    ax.axhline(1.0, color="#111827", linestyle="--", linewidth=1.1, label="Trimestre neutro (IVE = 1.00)")
    ax.bar_label(b_ive, fmt="%.3f", padding=4, fontsize=9)
    ax.set_ylim(0, ive_q.max() * 1.18)
    ax.set_title("Índice de Variación Estacional (IVE) por Quarter (Empresa)", loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel("IVE (suma = 4.000)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", fontsize=9)

    ax = axes[0, 1]
    etq_q = [f"{a}-Q{t}" for a, t in serie_q_emp.index]
    xq = np.arange(len(etq_q))
    ax.plot(xq, serie_q_emp.values / 1e6, marker="o", markersize=3.5, linewidth=1.8, color="#0F172A", label="Original")
    ax.plot(xq, serie_q_desest.values / 1e6, marker="s", markersize=3.5, linewidth=2.0, color=COLOR_MARGEN, label="Desestacionalizada (Ventas ÷ IVE)")
    ax.set_xticks(xq[::4], etq_q[::4], rotation=0)
    ax.set_ylim(0, serie_q_emp.max() / 1e6 * 1.15)
    ax.set_title("Ventas por Quarter: originales vs. desestacionalizadas (Empresa)", loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel("Ventas netas trimestrales (M USD)")
    ax.legend(loc="upper left", fontsize=9)

    ax = axes[1, 0]
    ax.plot(var_anual_emp.index, var_anual_emp["media"] / 1e6, marker="o", linewidth=2.0, color=COLOR_PRIMARIO, label="Media semanal (M USD)")
    ax.plot(var_anual_emp.index, var_anual_emp["desv"] / 1e6, marker="s", linewidth=2.0, color=COLOR_ALERTA, label="Desviación estándar semanal (M USD)")
    ax.set_title("Total empresa: nivel medio vs. dispersión semanal por año", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Año calendario")
    ax.set_ylabel("Millones de USD semanales")
    ax.legend(loc="upper left", fontsize=9)

    ax = axes[1, 1]
    b_cv = ax.bar(cv_horizontes.index, cv_horizontes.values, color=[COLOR_ALERTA, COLOR_COSTO, COLOR_WEB, COLOR_MARGEN], width=0.55)
    ax.bar_label(b_cv, fmt="%.1f%%", padding=4, fontsize=9)
    ax.set_ylim(0, cv_horizontes.max() * 1.2)
    ax.set_title("Dispersión relativa residual por horizonte (Total empresa, 2021-2025)", loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel("Coeficiente de variación desestacionalizado (%)")
    ax.grid(axis="x", visible=False)

    plt.tight_layout()
    plt.show()


def graficar_evolucion_interanual(interanual: pd.DataFrame, venta_anual_calendario: pd.Series) -> None:
    """Dibuja las barras anuales de crecimiento interanual con COLORES_ANIO (4.7)."""
    fig, ax = plt.subplots(figsize=(12, 5.2))
    anios_eje = interanual.index.astype(str)
    barras = ax.bar(anios_eje, venta_anual_calendario / 1e6, color=[COLORES_ANIO[int(a)] for a in interanual.index], width=0.6)
    etiquetas = [
        f"${v / 1e6:.2f}M" if pd.isna(c) else f"${v / 1e6:.2f}M\n({c:+.1f}%)"
        for v, c in zip(venta_anual_calendario, interanual["Variación calendario (%)"])
    ]
    ax.bar_label(barras, labels=etiquetas, padding=4, fontsize=9)
    ax.set_ylim(0, venta_anual_calendario.max() / 1e6 * 1.2)
    ax.set_title("Evolución interanual de las ventas netas (2018-2025)", loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel("Año calendario")
    ax.set_ylabel("Ventas netas (millones de USD)")
    ax.grid(axis="x", visible=False)
    plt.tight_layout()
    plt.show()


def graficar_descomposicion_y_acf_pacf(res: dict[str, Any]) -> None:
    """Dibuja el panel 2x2 de descomposición clásica 2x52 y stem plots ACF/PACF (4.7)."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 9.5))

    ax = axes[0, 0]
    ax.plot(res["serie_semanal_ts"].index, res["serie_semanal_ts"].values / 1e6, color=COLOR_NEUTRO_CLARO, linewidth=1.2, label="Serie semanal observada")
    ax.plot(res["tendencia_ts"].index, res["tendencia_ts"].values / 1e6, color=COLOR_PRIMARIO, linewidth=2.4, label="Tendencia (media móvil 2×52)")
    ax.set_title(f"Descomposición semanal: serie y tendencia (F_T = {res['fuerza_tendencia']:.2f})", loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel("Ventas netas semanales (M USD)")
    ax.legend(loc="upper left", fontsize=9)

    ax = axes[0, 1]
    ax.plot(res["estacional_ts"].index, res["estacional_ts"].values / 1e6, color=COLOR_WEB, linewidth=1.5, label="Componente estacional (m=52)")
    ax.plot(res["residuo_ts"].index, res["residuo_ts"].values / 1e6, color=COLOR_ALERTA, linewidth=1.0, alpha=0.65, label="Residuo irregular")
    ax.axhline(0, color="#444444", linewidth=0.9, linestyle="--")
    ax.set_title(f"Componente estacional y residuo (F_S = {res['fuerza_estacional']:.2f})", loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel("Desvío respecto a tendencia (M USD)")
    ax.legend(loc="upper left", fontsize=9)

    lags_eje = np.arange(1, res["max_lag_ts"] + 1)
    banda_ic = res["banda_ic_95"]
    for ax, serie_corr, titulo_corr, color_corr in [
        (axes[1, 0], res["acf_vals"][1:], "Autocorrelación semanal (ACF, rezagos 1 a 56)", COLOR_PRIMARIO),
        (axes[1, 1], res["pacf_vals"][1:], "Autocorrelación parcial (PACF, rezagos 1 a 56)", COLOR_MARGEN),
    ]:
        ax.vlines(lags_eje, 0, serie_corr, color=color_corr, linewidth=1.8)
        ax.plot(lags_eje, serie_corr, "o", color=color_corr, markersize=3.8)
        ax.axhline(0, color="#333333", linewidth=0.9)
        ax.axhline(banda_ic, color=COLOR_ALERTA, linestyle="--", linewidth=1.1, label=f"Banda 95% (±{banda_ic:.2f})")
        ax.axhline(-banda_ic, color=COLOR_ALERTA, linestyle="--", linewidth=1.1)
        for lag_ref in [1, 4, 13, 26, 52]:
            ax.axvline(lag_ref, color="#CCCCCC", linestyle=":", linewidth=1.0)
        ax.set_xlim(0, res["max_lag_ts"] + 1)
        ax.set_ylim(-0.35, 1.0)
        ax.set_title(titulo_corr, loc="left", fontsize=12, fontweight="bold")
        ax.set_xlabel("Rezago en semanas (k)")
        ax.set_ylabel("Coeficiente")
        ax.legend(loc="upper right", fontsize=9)

    plt.tight_layout()
    plt.show()


def graficar_bivariado_semanal(biv_val: pd.DataFrame, orden_tipos: list[str]) -> None:
    """Dibuja lag plots t-1 y t-52 más barplots por campaña y Quarter (4.8)."""
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 10.5))
    norm = biv_val[~biv_val["es_campana"]]
    camp = biv_val[biv_val["es_campana"]]

    ax = axes[0, 0]
    ax.scatter(norm["venta_semana_anterior"] / 1e6, norm["venta_neta"] / 1e6, alpha=0.55, s=26, color=COLOR_NEUTRO, label="Semana normal")
    ax.scatter(camp["venta_semana_anterior"] / 1e6, camp["venta_neta"] / 1e6, alpha=0.90, s=46, color=COLOR_ALERTA, marker="D", label="Semana de campaña / post-evento")
    x1_grid = np.linspace(biv_val["venta_semana_anterior"].min() / 1e6, biv_val["venta_semana_anterior"].max() / 1e6, 100)
    m1, b1 = np.polyfit(biv_val["venta_semana_anterior"] / 1e6, biv_val["venta_neta"] / 1e6, 1)
    ax.plot(x1_grid, m1 * x1_grid + b1, color=COLOR_PRIMARIO, linewidth=2.0, label=f"Tendencia lineal (pendiente={m1:.2f})")
    deciles = pd.qcut(norm["venta_semana_anterior"], 8, duplicates="drop")
    curva_d = norm.groupby(deciles, observed=True)[["venta_semana_anterior", "venta_neta"]].median() / 1e6
    ax.plot(curva_d["venta_semana_anterior"], curva_d["venta_neta"], color=COLOR_MARGEN, linewidth=2.0, linestyle="--", label="Mediana por octiles (normales)")
    ax.set_title("Lag plot: venta_neta (t) vs. venta_semana_anterior (t-1) — Empresa", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Venta semana anterior t-1 (M USD)")
    ax.set_ylabel("Venta neta semanal t (M USD)")
    ax.legend(loc="upper left", fontsize=9)

    ax = axes[0, 1]
    ax.scatter(norm["venta_hace_52_semanas"] / 1e6, norm["venta_neta"] / 1e6, alpha=0.55, s=26, color=COLOR_WEB, label="Semana normal")
    ax.scatter(camp["venta_hace_52_semanas"] / 1e6, camp["venta_neta"] / 1e6, alpha=0.90, s=46, color=COLOR_COSTO, marker="D", label="Semana de campaña / post-evento")
    x52_grid = np.linspace(biv_val["venta_hace_52_semanas"].min() / 1e6, biv_val["venta_hace_52_semanas"].max() / 1e6, 100)
    m52, b52 = np.polyfit(biv_val["venta_hace_52_semanas"] / 1e6, biv_val["venta_neta"] / 1e6, 1)
    ax.plot(x52_grid, m52 * x52_grid + b52, color=COLOR_PRIMARIO, linewidth=2.0, label=f"Tendencia lineal (pendiente={m52:.2f})")
    ax.set_title("Lag plot estacional: venta_neta (t) vs. hace 52 semanas (t-52) — Empresa", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Venta hace 52 semanas t-52 (M USD)")
    ax.set_ylabel("Venta neta semanal t (M USD)")
    ax.legend(loc="upper left", fontsize=9)

    ax = axes[1, 0]
    sns.barplot(data=biv_val, y="tipo_semana", x="venta_neta", order=orden_tipos, ax=ax, color=COLOR_PRIMARIO, errorbar=("ci", 95))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x / 1e6:.1f}M"))
    ax.set_title("Venta semanal promedio por tipo de semana comercial (Empresa, IC 95%)", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Ventas netas semanales promedio (USD)")
    ax.set_ylabel("Tipo de semana")
    ax.grid(axis="y", visible=False)

    ax = axes[1, 1]
    sns.barplot(
        data=biv_val, x="quarter_etq", y="venta_neta", order=["Q1", "Q2", "Q3", "Q4"], ax=ax,
        hue="quarter_etq", palette=[COLOR_NEUTRO, COLOR_WEB, COLOR_WEB, COLOR_COSTO], legend=False, errorbar=("ci", 95),
    )
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x / 1e6:.1f}M"))
    ax.set_title("Venta semanal promedio por Quarter (Empresa, IC 95%)", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Trimestre calendario (Quarter)")
    ax.set_ylabel("Ventas netas semanales promedio (USD)")
    ax.grid(axis="x", visible=False)

    plt.tight_layout()
    plt.show()


def graficar_curva_e_importancia(
    pred_df: pd.DataFrame,
    cols_curva: list[str],
    imp_serie: pd.Series,
    titulo_curva: str,
    titulo_imp: str,
    xlabel_imp: str = "Importancia (%)",
) -> None:
    """Grafica Venta real vs. Pronosticado en prueba junto con la importancia o impacto en español."""
    fig, axes = plt.subplots(1, 2, figsize=(17, 4.5), gridspec_kw={"width_ratios": [1.32, 1.0]})
    ax = axes[0]
    estilos = {
        "Venta real": {"color": "#0F172A", "lw": 2.2, "ls": "-"},
        "Regresión lineal (OLS)": {"color": COLOR_PRIMARIO, "lw": 1.8, "ls": "-"},
        "OLS Reducido + Fourier": {"color": COLOR_MARGEN, "lw": 1.8, "ls": "-"},
        "Boosting de árboles": {"color": COLOR_COSTO, "lw": 1.8, "ls": "--"},
        "Referencia: año anterior": {"color": COLOR_ALERTA, "lw": 1.4, "ls": ":"},
    }
    for col in cols_curva:
        est = estilos.get(col, {"color": COLOR_WEB, "lw": 1.5, "ls": "-"})
        ax.plot(pred_df.index, pred_df[col], label=col, color=est["color"], linewidth=est["lw"], linestyle=est["ls"])
    y_max_curva = float(pred_df[cols_curva].max().max())
    ax.set_ylim(top=y_max_curva * 1.18)
    ax.set_title(titulo_curva, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Sábado de cierre de la semana", fontsize=10)
    ax.xaxis.set_major_formatter(DateFormatter("%m/%Y"))
    ax.set_ylabel("Ventas netas semanales (USD)", fontsize=10)
    ax.yaxis.set_major_formatter(fmt_dolares)
    ax.legend(ncol=2, loc="upper left", fontsize=9, frameon=True)

    ax2 = axes[1]
    s_ord = imp_serie.rename(index=ETIQUETAS_MODELADO_ES).sort_values()
    es_moneda = (s_ord.values < 0).any() or ("USD" in xlabel_imp)
    col_imp = [COLOR_ALERTA if v < 0 else COLOR_PRIMARIO for v in s_ord.values]
    bars = ax2.barh(s_ord.index, s_ord.values, color=col_imp)
    if (s_ord.values < 0).any():
        ax2.axvline(0, color="#334155", linewidth=1.0)
        span = max(abs(s_ord.min()), abs(s_ord.max()), 1.0)
        ax2.set_xlim(s_ord.min() - span * 0.30, s_ord.max() + span * 0.30)
        if es_moneda:
            ax2.xaxis.set_major_formatter(fmt_dolares)
    else:
        ax2.set_xlim(0, max(s_ord.max(), 1.0) * 1.25)
        ax2.xaxis.set_major_formatter(fmt_dolares if es_moneda else fmt_porcentaje)
    for b, v in zip(bars, s_ord.values):
        txt = f"${v:+,.0f}" if es_moneda else f"{v:.1f}%"
        offset = (ax2.get_xlim()[1] - ax2.get_xlim()[0]) * 0.016
        xpos = v + offset if v >= 0 else v - offset
        ha = "left" if v >= 0 else "right"
        ax2.text(xpos, b.get_y() + b.get_height() / 2, txt, va="center", ha=ha, fontsize=9)
    ax2.set_title(titulo_imp, loc="left", fontsize=12, fontweight="bold")
    ax2.set_xlabel(xlabel_imp, fontsize=10)
    ax2.grid(axis="y", visible=False)
    plt.tight_layout()
    plt.show()


def graficar_evolucion_ensayos_y_sobreajuste(
    df_evolucion: pd.DataFrame, mae_ref_364_pct: float, orden_ensayos: list[str]
) -> None:
    """Dibuja la evolución de MAE (% media) en los 6 ensayos y el control de sobreajuste (6.4b)."""
    pivot_mae_pct = df_evolucion.pivot(index="Ensayo", columns="Modelo", values="MAE (% media)").reindex(orden_ensayos)
    fig, axes = plt.subplots(1, 2, figsize=(17, 5.2), gridspec_kw={"width_ratios": [1.18, 1.08]})

    ax = axes[0]
    ypos = np.arange(len(pivot_mae_pct))
    h_bar = 0.34
    ax.barh(ypos - h_bar / 2, pivot_mae_pct["Regresión lineal (OLS)"], height=h_bar, color=COLOR_PRIMARIO, label="Regresión lineal (OLS)")
    ax.barh(ypos + h_bar / 2, pivot_mae_pct["Boosting de árboles"], height=h_bar, color=COLOR_COSTO, label="Boosting de árboles")
    ax.axvline(mae_ref_364_pct, color=COLOR_ALERTA, linestyle="--", linewidth=1.2, label=f"Referencia año anterior ({mae_ref_364_pct:.1f}%)")
    for y_i, v_ols, v_gb in zip(ypos, pivot_mae_pct["Regresión lineal (OLS)"], pivot_mae_pct["Boosting de árboles"]):
        ax.text(v_ols + 0.3, y_i - h_bar / 2, f"{v_ols:.2f}%", va="center", fontsize=9, fontweight="bold", color=COLOR_PRIMARIO)
        ax.text(v_gb + 0.3, y_i + h_bar / 2, f"{v_gb:.2f}%", va="center", fontsize=9)
    ax.set_yticks(ypos, pivot_mae_pct.index)
    ax.invert_yaxis()
    ax.set_xlim(0, 29)
    ax.xaxis.set_major_formatter(fmt_porcentaje)
    ax.set_title("Evolución del MAE (% media) en los 6 ensayos", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("MAE semanal en prueba (% sobre la venta real media)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=9, frameon=True)

    ax2 = axes[1]
    sub_ov = df_evolucion[df_evolucion["Ensayo"].isin([
        "1. Base (t-1 y t-52)", "2. Base + Calendario", "4a. Reducido (VIF <= 5)", "4b. Reducido + Fourier"
    ])].copy()
    nombres_paso = {
        "1. Base (t-1 y t-52)": "Ensayo 1 (Base)",
        "2. Base + Calendario": "Ensayo 2 (+ Calendario)",
        "4a. Reducido (VIF <= 5)": "Ensayo 4a (VIF <= 5)",
        "4b. Reducido + Fourier": "Ensayo 4b (+ Fourier)",
    }
    nombres_mod = {"Regresión lineal (OLS)": "OLS", "Boosting de árboles": "Boosting"}
    etiq_ov = [f"{nombres_paso[r['Ensayo']]} — {nombres_mod[r['Modelo']]}" for _, r in sub_ov.iterrows()]
    yp2 = np.arange(len(sub_ov))
    ax2.barh(yp2 - 0.18, sub_ov["MAE entreno (USD)"], height=0.34, color=COLOR_NEUTRO_CLARO, label="MAE entrenamiento (275 sem.)")
    ax2.barh(yp2 + 0.18, sub_ov["MAE (USD)"], height=0.34, color=COLOR_PRIMARIO, label="MAE prueba ciega (69 sem.)")
    for i, (_, r) in enumerate(sub_ov.iterrows()):
        ax2.text(max(r["MAE entreno (USD)"], r["MAE (USD)"]) + 280, yp2[i], f"Ratio: {r['Prueba / Entreno']:.2f}x", va="center", fontsize=9)
    ax2.set_yticks(yp2, etiq_ov)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(sub_ov["MAE (USD)"].max(), sub_ov["MAE entreno (USD)"].max()) * 1.34)
    ax2.xaxis.set_major_formatter(fmt_dolares)
    ax2.set_title("Control de sobreajuste: MAE Entrenamiento vs. Prueba", loc="left", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Error medio absoluto semanal (USD)")
    ax2.grid(axis="y", visible=False)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=9, frameon=True)

    plt.tight_layout()
    plt.show()


def graficar_serie_comparativa_final(predicciones_prueba: pd.DataFrame, ubicacion: str) -> None:
    """Dibuja la serie semanal Venta real vs modelos seleccionados en las 69 semanas de prueba (6.6)."""
    fig, ax = plt.subplots(figsize=(16, 4.6))
    predicciones_prueba[
        ["Venta real", "OLS Reducido + Fourier", "Regresión lineal (Base + Cal.)", "Boosting de árboles", "Referencia anual"]
    ].plot(
        ax=ax, x_compat=True, linewidth=1.9,
        color=["#0F172A", COLOR_MARGEN, COLOR_PRIMARIO, COLOR_COSTO, COLOR_ALERTA],
    )
    ax.set_ylim(top=predicciones_prueba.max().max() * 1.18)
    ax.set_title(f"Comparativa final en prueba ({ubicacion}): Venta real vs. modelos seleccionados", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Sábado de cierre de la semana (07/09/2024 a 27/12/2025)")
    ax.xaxis.set_major_formatter(DateFormatter("%m/%Y"))
    ax.set_ylabel("Ventas netas semanales (USD)")
    ax.yaxis.set_major_formatter(fmt_dolares)
    ax.legend(ncol=3, loc="upper left", fontsize=9, frameon=True)
    plt.tight_layout()
    plt.show()


def graficar_estabilidad_tscv(
    df_tscv: pd.DataFrame, etiquetas_pliegue_fechas: dict[str, str], ubicacion: str
) -> None:
    """Dibuja el MAE por pliegue en TimeSeriesSplit con rangos de fecha reales (6.6)."""
    orden_tscv = [
        "Regresión lineal (Base + Cal.)",
        "Modelo Reducido (VIF <= 5)",
        "OLS Reducido + Fourier",
        "Boosting de árboles",
        "Referencia anual",
    ]
    fig, ax2 = plt.subplots(figsize=(16, 4.6))
    tabla_pliegues = df_tscv.pivot(index="Pliegue", columns="Método", values="MAE (USD)")[orden_tscv]
    tabla_pliegues.index = [etiquetas_pliegue_fechas[p] for p in tabla_pliegues.index]
    tabla_pliegues.plot(
        kind="bar", ax=ax2, width=0.78, rot=0,
        color=[COLOR_PRIMARIO, COLOR_WEB, COLOR_MARGEN, COLOR_COSTO, COLOR_ALERTA],
    )
    ax2.set_title(f"Estabilidad histórica: MAE por pliegue en TimeSeriesSplit ({ubicacion}, 40 semanas por pliegue)", loc="left", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Ventana cronológica de validación (rango de fechas de cada pliegue)")
    ax2.set_ylabel("MAE semanal (USD)")
    ax2.yaxis.set_major_formatter(fmt_dolares)
    ax2.grid(axis="x", visible=False)
    ax2.legend(ncol=3, loc="upper right", fontsize=9, frameon=True)
    plt.tight_layout()
    plt.show()


def graficar_proyeccion_2025(res_anual: dict[str, Any], ubicacion: str) -> None:
    """Dibuja el horizonte semanal y mensual agregado de 2025 con 3 barras por mes (6.8)."""
    test_anual = res_anual["test_anual"]
    mensual = res_anual["mensual"]

    fig, axes = plt.subplots(1, 2, figsize=(17, 4.6), gridspec_kw={"width_ratios": [1.28, 1.05]})
    ax = axes[0]
    test_anual.rename(columns={
        "venta_neta": "Venta real 2025",
        "Proyección anual (OLS)": "OLS Base + Calendario",
        "Proyección anual (OLS + Fourier)": "OLS + Fourier",
    })[["Venta real 2025", "OLS Base + Calendario", "OLS + Fourier"]].plot(
        ax=ax, x_compat=True, linewidth=1.9, color=["#0F172A", COLOR_PRIMARIO, COLOR_MARGEN]
    )
    ax.set_title(f"Horizonte semanal 2025 ({len(test_anual)} semanas — {ubicacion})", loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel("Sábado de cierre (2025)")
    ax.xaxis.set_major_formatter(DateFormatter("%m/%Y"))
    ax.set_ylabel("Ventas netas semanales (USD)")
    ax.yaxis.set_major_formatter(fmt_dolares)
    ax.legend(loc="upper left", fontsize=9, frameon=True)

    ax2 = axes[1]
    meses_lbl = [MESES_ES[d.month - 1] for d in mensual.index]
    xm = np.arange(len(meses_lbl))
    w_m = 0.26
    ax2.bar(xm - w_m, mensual["venta_neta"], width=w_m, color="#0F172A", label="Venta real 2025")
    ax2.bar(xm, mensual["Proyección anual (OLS)"], width=w_m, color=COLOR_PRIMARIO, label="OLS Base + Calendario")
    ax2.bar(xm + w_m, mensual["Proyección anual (OLS + Fourier)"], width=w_m, color=COLOR_MARGEN, label="OLS + Fourier")
    ax2.set_xticks(xm, meses_lbl)
    ax2.set_title(f"Horizonte mensual agregado 2025 (12 meses — {ubicacion})", loc="left", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Mes de cierre (2025)")
    ax2.set_ylabel("Ventas netas mensuales (USD)")
    ax2.yaxis.set_major_formatter(fmt_dolares)
    ax2.grid(axis="x", visible=False)
    ax2.legend(loc="upper left", fontsize=9, frameon=True)

    plt.tight_layout()
    plt.show()
