"""Cálculo de métricas, comparativas de ensayos y verificaciones de cierre."""

from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from .config import (
    COLUMNAS_CONTABLES_ESPERADAS,
    ETIQUETAS_MODELADO_ES,
    FILAS_CONTABLES_ESPERADAS,
    INDICADORES_EVENTOS_RL,
    VARIABLES_CAL_RL,
    VARIABLES_COMPLETO_SIN_FOURIER_RL,
    VENTAS_NETAS_CONTROL,
)
from .datos import validar_nulos


def resumir_metricas_modelo(
    nombre_modelo: str,
    y_real: pd.Series,
    y_pred: np.ndarray | pd.Series,
    y_ent_real: pd.Series | None = None,
    y_ent_pred: np.ndarray | pd.Series | None = None,
) -> dict[str, float | str]:
    """Calcula Venta real media, Pronóstico medio, Sesgo medio, MAE, MAPE, RMSE, R² y Prueba/Entreno."""
    mae_prueba = float(mean_absolute_error(y_real, y_pred))
    media_real = float(np.mean(y_real))
    media_pred = float(np.mean(y_pred))
    fila: dict[str, float | str] = {
        "Modelo": nombre_modelo,
        "Venta real media (USD)": media_real,
        "Pronóstico medio (USD)": media_pred,
        "Sesgo medio (USD)": float(np.mean(y_pred - y_real)),
        "MAE (USD)": mae_prueba,
        "MAE (% media)": mae_prueba / media_real * 100,
        "MAPE (%)": float((np.abs(y_real - y_pred) / y_real).mean() * 100),
        "RMSE (USD)": float(np.sqrt(mean_squared_error(y_real, y_pred))),
        "R²": float(r2_score(y_real, y_pred)),
    }
    if y_ent_real is not None and y_ent_pred is not None:
        mae_ent = float(mean_absolute_error(y_ent_real, y_ent_pred))
        fila["MAE entreno (USD)"] = mae_ent
        fila["Prueba / Entreno"] = mae_prueba / mae_ent if mae_ent > 0 else np.nan
    return fila


def metricas_horizonte_2025(
    horizonte_etq: str, modelo_etq: str, real: pd.Series, pred: pd.Series | np.ndarray
) -> dict[str, float | str]:
    """Calcula Venta real media/total, Pronosticado, Diferencia y métricas por horizonte de 2025."""
    real_m = float(np.mean(real))
    pred_m = float(np.mean(pred))
    mae = float(mean_absolute_error(real, pred))
    es_total_unico = len(real) == 1
    return {
        "Horizonte en 2025": horizonte_etq,
        "Modelo": modelo_etq,
        "Venta real por período (USD)": real_m,
        "Pronosticado por período (USD)": pred_m,
        "Diferencia por período (USD)": pred_m - real_m,
        "Diferencia (%)": (pred_m - real_m) / real_m * 100,
        "MAE (USD)": mae,
        "MAE (% media)": mae / real_m * 100,
        "RMSE (USD)": np.nan if es_total_unico else float(np.sqrt(mean_squared_error(real, pred))),
        "R²": np.nan if es_total_unico else float(r2_score(real, pred)),
    }


def comparar_contra_base_e2(tabla_e1: pd.DataFrame, tabla_e2: pd.DataFrame) -> pd.DataFrame:
    """Construye la tabla comparativa detallada del Ensayo 2 (+ Calendario) frente a Ensayo 1."""
    return pd.DataFrame({
        "Venta real media (USD)": tabla_e2["Venta real media (USD)"],
        "Pronóstico medio (USD)": tabla_e2["Pronóstico medio (USD)"],
        "Sesgo medio (USD)": tabla_e2["Sesgo medio (USD)"],
        "MAE Base (USD)": tabla_e1["MAE (USD)"],
        "MAE + Calendario (USD)": tabla_e2["MAE (USD)"],
        "Cambio MAE (%)": (tabla_e2["MAE (USD)"] / tabla_e1["MAE (USD)"] - 1) * 100,
        "MAE (% media)": tabla_e2["MAE (% media)"],
        "RMSE (USD)": tabla_e2["RMSE (USD)"],
        "R² Base": tabla_e1["R²"],
        "R² + Calendario": tabla_e2["R²"],
        "Prueba / Entreno": tabla_e2["Prueba / Entreno"],
    })


def resumir_efectos_calendario_e2(
    modelos_e2: dict[str, Any], media_prueba: float
) -> tuple[pd.Series, pd.DataFrame]:
    """Extrae efectos marginales en USD del Ensayo 2 y construye la tabla ordenada por impacto."""
    efectos_cal_usd = pd.Series(modelos_e2["OLS"].coef_[2:], index=INDICADORES_EVENTOS_RL)
    tabla = pd.DataFrame({
        "Evento comercial": [ETIQUETAS_MODELADO_ES[k] for k in INDICADORES_EVENTOS_RL],
        "Efecto semanal estimado en OLS (USD)": efectos_cal_usd.values,
        "Efecto sobre la venta media (%)": efectos_cal_usd.values / media_prueba * 100,
        "Importancia en Boosting (%)": modelos_e2["Boosting"].feature_importances_[2:] * 100,
    }).set_index("Evento comercial").sort_values("Efecto semanal estimado en OLS (USD)", ascending=False)
    return efectos_cal_usd, tabla


def resumir_ensayos_1_a_3(etapas: list[tuple[str, int, pd.DataFrame]]) -> pd.DataFrame:
    """Agrupa las métricas clave de los ensayos 1 a 3b en MultiIndex (Ensayo, Modelo)."""
    filas = []
    for nom_ens, n_v, tab_e in etapas:
        for mod_nom in ["Regresión lineal (OLS)", "Boosting de árboles"]:
            r_m = tab_e.loc[mod_nom]
            filas.append({
                "Ensayo": nom_ens,
                "Modelo": mod_nom,
                "N° var.": n_v,
                "Venta real media (USD)": r_m["Venta real media (USD)"],
                "Pronóstico medio (USD)": r_m["Pronóstico medio (USD)"],
                "Sesgo medio (USD)": r_m["Sesgo medio (USD)"],
                "MAE (USD)": r_m["MAE (USD)"],
                "MAE (% media)": r_m["MAE (% media)"],
                "RMSE (USD)": r_m["RMSE (USD)"],
                "R²": r_m["R²"],
            })
    return pd.DataFrame(filas).set_index(["Ensayo", "Modelo"])


def auditar_coeficientes_3b(
    modelos_e2: dict[str, Any], modelos_e3b: dict[str, Any]
) -> tuple[pd.DataFrame, pd.Series]:
    """Compara coeficientes OLS del Ensayo 2 frente al Ensayo 3b e importancia en Boosting."""
    coef_e2_map = pd.Series(modelos_e2["OLS"].coef_, index=VARIABLES_CAL_RL)
    coef_3b = pd.Series(modelos_e3b["OLS"].coef_, index=VARIABLES_COMPLETO_SIN_FOURIER_RL)
    imp_3b = pd.Series(modelos_e3b["Boosting"].feature_importances_ * 100, index=VARIABLES_COMPLETO_SIN_FOURIER_RL)
    diag = pd.DataFrame({
        "Variable": [ETIQUETAS_MODELADO_ES[c] for c in VARIABLES_COMPLETO_SIN_FOURIER_RL],
        "Coeficiente OLS en Ensayo 2 (8 var.)": [coef_e2_map.get(c, np.nan) for c in VARIABLES_COMPLETO_SIN_FOURIER_RL],
        "Coeficiente OLS en Ensayo 3b (14 var.)": coef_3b.values,
        "Importancia en Boosting 3b (%)": imp_3b.values,
    }).set_index("Variable")
    return diag, imp_3b


def construir_tabla_evolucion_completa(
    tabla_e1: pd.DataFrame, registro_ensayos: list[dict[str, Any]]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Construye el DataFrame de evolución y la tabla completa anclada en 0. Referencia base."""
    df_evolucion = pd.DataFrame(registro_ensayos)
    filas_ref_evo = [
        {
            "Ensayo": "0. Referencia base",
            "Modelo": "Referencia: semana anterior (t-1)",
            "N° var.": 1,
            "Venta real media (USD)": tabla_e1.loc["Referencia: semana anterior", "Venta real media (USD)"],
            "Pronóstico medio (USD)": tabla_e1.loc["Referencia: semana anterior", "Pronóstico medio (USD)"],
            "Sesgo medio (USD)": tabla_e1.loc["Referencia: semana anterior", "Sesgo medio (USD)"],
            "MAE (USD)": tabla_e1.loc["Referencia: semana anterior", "MAE (USD)"],
            "MAE (% media)": tabla_e1.loc["Referencia: semana anterior", "MAE (% media)"],
            "RMSE (USD)": tabla_e1.loc["Referencia: semana anterior", "RMSE (USD)"],
            "R²": tabla_e1.loc["Referencia: semana anterior", "R²"],
            "MAE entreno (USD)": np.nan,
            "Prueba / Entreno": np.nan,
        },
        {
            "Ensayo": "0. Referencia base",
            "Modelo": "Referencia: año anterior (t-52)",
            "N° var.": 1,
            "Venta real media (USD)": tabla_e1.loc["Referencia: año anterior", "Venta real media (USD)"],
            "Pronóstico medio (USD)": tabla_e1.loc["Referencia: año anterior", "Pronóstico medio (USD)"],
            "Sesgo medio (USD)": tabla_e1.loc["Referencia: año anterior", "Sesgo medio (USD)"],
            "MAE (USD)": tabla_e1.loc["Referencia: año anterior", "MAE (USD)"],
            "MAE (% media)": tabla_e1.loc["Referencia: año anterior", "MAE (% media)"],
            "RMSE (USD)": tabla_e1.loc["Referencia: año anterior", "RMSE (USD)"],
            "R²": tabla_e1.loc["Referencia: año anterior", "R²"],
            "MAE entreno (USD)": np.nan,
            "Prueba / Entreno": np.nan,
        },
    ]
    tabla_sobreajuste = (
        pd.concat([pd.DataFrame(filas_ref_evo), df_evolucion], ignore_index=True)
        .set_index(["Ensayo", "Modelo"])[[
            "N° var.", "Venta real media (USD)", "Pronóstico medio (USD)", "Sesgo medio (USD)",
            "MAE (USD)", "MAE (% media)", "RMSE (USD)", "R²", "MAE entreno (USD)", "Prueba / Entreno",
        ]]
    )
    return df_evolucion, tabla_sobreajuste


def comparar_rezago_364_vs_retail_week(
    datos: pd.DataFrame,
    idx_entrenamiento: pd.DatetimeIndex,
    idx_prueba: pd.DatetimeIndex,
    pred_e2: pd.DataFrame,
) -> tuple[pd.DataFrame, float, float]:
    """Compara la alineación por 364 días (shift 52) frente al emparejamiento por retail_week."""
    sub_prueba = datos.loc[idx_prueba]
    y_test = datos.loc[idx_prueba, "venta_neta"]
    dias_desfase_rw = (sub_prueba.index - pd.to_datetime(sub_prueba["fecha_ref_rw"])).dt.days
    dias_2025 = int(dias_desfase_rw[sub_prueba.index.year == 2025].mode().iloc[0])

    cols_cal_rw = ["venta_semana_anterior", "venta_anio_anterior"] + INDICADORES_EVENTOS_RL
    idx_tr_rw = datos.loc[idx_entrenamiento].dropna(subset=["venta_anio_anterior"]).index
    mod_ols_rw = LinearRegression().fit(datos.loc[idx_tr_rw, cols_cal_rw], datos.loc[idx_tr_rw, "venta_neta"])
    pred_ols_rw = pd.Series(mod_ols_rw.predict(datos.loc[idx_prueba, cols_cal_rw]), index=idx_prueba)

    filas_364 = []
    for etiqueta_crit, dias_crit, serie_pred_crit in [
        ("OLS (Base + Calendario) con 364 días (shift 52, elegido)", 364, pred_e2["Regresión lineal (OLS)"]),
        ("OLS (Base + Calendario) con retail_week (371 días)", dias_2025, pred_ols_rw),
        ("Referencia año anterior con 364 días (shift 52, elegido)", 364, sub_prueba["venta_hace_52_semanas"]),
        ("Referencia año anterior con retail_week (371 días)", dias_2025, sub_prueba["venta_anio_anterior"]),
    ]:
        m_c = resumir_metricas_modelo(etiqueta_crit, y_test, serie_pred_crit)
        filas_364.append({
            "Modelo y criterio de rezago anual": etiqueta_crit,
            "Días en 2025": dias_crit,
            "Venta real media (USD)": m_c["Venta real media (USD)"],
            "Pronóstico medio (USD)": m_c["Pronóstico medio (USD)"],
            "Sesgo medio (USD)": m_c["Sesgo medio (USD)"],
            "MAE prueba (USD)": m_c["MAE (USD)"],
            "MAE (% media)": m_c["MAE (% media)"],
            "RMSE prueba (USD)": m_c["RMSE (USD)"],
            "R² prueba": m_c["R²"],
        })

    verificacion = pd.DataFrame(filas_364).set_index("Modelo y criterio de rezago anual")
    mejora_ols = float((verificacion.iloc[0]["MAE prueba (USD)"] / verificacion.iloc[1]["MAE prueba (USD)"] - 1) * 100)
    mejora_ref = float((verificacion.iloc[2]["MAE prueba (USD)"] / verificacion.iloc[3]["MAE prueba (USD)"] - 1) * 100)
    return verificacion, mejora_ols, mejora_ref


def verificar_cierre_contable(
    df: pd.DataFrame,
    nulos_rezago_previos: int,
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
) -> dict[str, int | float]:
    """Ejecuta las aserciones de integridad contable y partición cronológica del Bloque 10."""
    assert df.shape == (FILAS_CONTABLES_ESPERADAS, COLUMNAS_CONTABLES_ESPERADAS), "Dimensiones inesperadas del dataset"
    validar_nulos(df, nulos_rezago_previos)
    assert abs(df["net_sales"].sum() - VENTAS_NETAS_CONTROL) < 0.01, "Descuadre de ventas netas"
    assert X_train.index.max() < X_test.index.min(), "La partición debe ser cronológica"
    assert X_test.index.max() < pd.Timestamp("2026-01-01"), "La prueba excede 2025"
    return {
        "filas": int(df.shape[0]),
        "columnas": int(df.shape[1]),
        "ventas_netas": float(df["net_sales"].sum()),
    }
