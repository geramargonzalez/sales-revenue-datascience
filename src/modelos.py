"""Definición, entrenamiento, validación temporal, inferencia y persistencia de modelos."""

from pathlib import Path
from typing import Any, Callable

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit, train_test_split

from .config import RUTA_ARTEFACTOS_MODELOS, UBICACIONES_OPERATIVAS, VARIABLES_BASE_RL
from .evaluacion import metricas_horizonte_2025, resumir_metricas_modelo
from .variables import (
    calcular_armonicos_fourier,
    calcular_indicadores_calendario_fecha,
    construir_calendario_minorista,
    construir_dataset_proyeccion_anual,
    construir_todas_las_variables_semanales,
)

# Fábricas por defecto: agregar aquí nuevos candidatos (p. ej. LightGBM) sin tocar el notebook
FABRICAS_MODELOS_DEFECTO: dict[str, Callable[[], Any]] = {
    "Regresión lineal (OLS)": LinearRegression,
    "Boosting de árboles": lambda: GradientBoostingRegressor(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=2,
        min_samples_leaf=5,
        loss="squared_error",
        random_state=42,
    ),
}


def construir_modelo(nombre: str, fabricas: dict[str, Callable[[], Any]] | None = None) -> Any:
    """Instancia un modelo candidato por nombre a partir del registro configurado."""
    catalogo = fabricas or FABRICAS_MODELOS_DEFECTO
    if nombre not in catalogo:
        raise ValueError(f"Modelo no registrado: {nombre}. Disponibles: {list(catalogo)}")
    return catalogo[nombre]()


def particionar_cronologico(
    datos: pd.DataFrame,
    columnas_iniciales: list[str] = VARIABLES_BASE_RL,
    test_size: float = 0.20,
) -> dict[str, Any]:
    """Divide la serie semanal cronológicamente (80/20) y construye la tabla resumen 5.2."""
    datos_train, datos_test = train_test_split(datos, test_size=test_size, shuffle=False)
    idx_train = datos_train.index
    idx_test = datos_test.index
    y_train = datos.loc[idx_train, "venta_neta"]
    y_test = datos.loc[idx_test, "venta_neta"]

    resumen_particion = pd.DataFrame([
        {
            "Tramo cronológico": "Entrenamiento (80%)",
            "Semanas": len(idx_train),
            "% de semanas": len(idx_train) / len(datos) * 100,
            "Desde": idx_train.min().strftime("%d/%m/%Y"),
            "Hasta": idx_train.max().strftime("%d/%m/%Y"),
            "Venta real media semanal (USD)": y_train.mean(),
            "Venta real total acumulada (USD)": y_train.sum(),
        },
        {
            "Tramo cronológico": "Prueba ciega (20%)",
            "Semanas": len(idx_test),
            "% de semanas": len(idx_test) / len(datos) * 100,
            "Desde": idx_test.min().strftime("%d/%m/%Y"),
            "Hasta": idx_test.max().strftime("%d/%m/%Y"),
            "Venta real media semanal (USD)": y_test.mean(),
            "Venta real total acumulada (USD)": y_test.sum(),
        },
    ]).set_index("Tramo cronológico")

    return {
        "datos_train": datos_train,
        "datos_test": datos_test,
        "idx_train": idx_train,
        "idx_test": idx_test,
        "X_train": datos.loc[idx_train, columnas_iniciales],
        "X_test": datos.loc[idx_test, columnas_iniciales],
        "y_train": y_train,
        "y_test": y_test,
        "media_prueba": float(y_test.mean()),
        "resumen_particion": resumen_particion,
    }


def ejecutar_ensayo(
    datos: pd.DataFrame,
    idx_train: pd.DatetimeIndex,
    idx_test: pd.DatetimeIndex,
    columnas: list[str],
    nombre_ensayo: str,
    registro_ensayos: list[dict[str, Any]] | None = None,
    fabricas_modelos: dict[str, Callable[[], Any]] | None = None,
    registrar: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Entrena modelos candidatos en el corte 80/20 común y devuelve tabla con Venta real primero."""
    assert datos[columnas].isna().sum().sum() == 0, f"Existen nulos inesperados en {nombre_ensayo}"
    assert datos.index.equals(idx_train.append(idx_test)), "Cambió el universo de semanas"

    X_tr = datos.loc[idx_train, columnas]
    X_te = datos.loc[idx_test, columnas]
    y_train = datos.loc[idx_train, "venta_neta"]
    y_test = datos.loc[idx_test, "venta_neta"]

    mod_ols = construir_modelo("Regresión lineal (OLS)", fabricas_modelos).fit(X_tr, y_train)
    mod_gb = construir_modelo("Boosting de árboles", fabricas_modelos).fit(X_tr, y_train)

    pred_df = pd.DataFrame({
        "Venta real": y_test,
        "Regresión lineal (OLS)": mod_ols.predict(X_te),
        "Boosting de árboles": mod_gb.predict(X_te),
        "Referencia: semana anterior": datos.loc[idx_test, "venta_semana_anterior"],
        "Referencia: año anterior": datos.loc[idx_test, "venta_hace_52_semanas"],
    }, index=idx_test)

    filas = [
        resumir_metricas_modelo(
            "Regresión lineal (OLS)", y_test, pred_df["Regresión lineal (OLS)"], y_train, mod_ols.predict(X_tr)
        ),
        resumir_metricas_modelo(
            "Boosting de árboles", y_test, pred_df["Boosting de árboles"], y_train, mod_gb.predict(X_tr)
        ),
        resumir_metricas_modelo("Referencia: semana anterior", y_test, pred_df["Referencia: semana anterior"]),
        resumir_metricas_modelo("Referencia: año anterior", y_test, pred_df["Referencia: año anterior"]),
    ]
    tabla = pd.DataFrame(filas).set_index("Modelo")

    if registrar and registro_ensayos is not None:
        for modelo_nom, row in tabla.iterrows():
            if modelo_nom.startswith("Referencia:"):
                continue
            registro_ensayos.append({
                "Ensayo": nombre_ensayo,
                "N° var.": len(columnas),
                "Modelo": modelo_nom,
                "Venta real media (USD)": row["Venta real media (USD)"],
                "Pronóstico medio (USD)": row["Pronóstico medio (USD)"],
                "Sesgo medio (USD)": row["Sesgo medio (USD)"],
                "MAE (USD)": row["MAE (USD)"],
                "MAE (% media)": row["MAE (% media)"],
                "RMSE (USD)": row["RMSE (USD)"],
                "R²": row["R²"],
                "MAE entreno (USD)": row.get("MAE entreno (USD)", np.nan),
                "Prueba / Entreno": row.get("Prueba / Entreno", np.nan),
            })

    return tabla, pred_df, {"OLS": mod_ols, "Boosting": mod_gb}


def construir_top_errores_e1(pred_e1: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """Devuelve las semanas con mayor error absoluto del Ensayo 1 con contexto comercial."""
    fechas_top = (pred_e1["Regresión lineal (OLS)"] - pred_e1["Venta real"]).abs().nlargest(top_n).index
    contexto_fechas = {
        pd.Timestamp("2025-12-20"): "Previa de Navidad 2025",
        pd.Timestamp("2025-01-04"): "1ª semana enero (post-Navidad)",
        pd.Timestamp("2024-12-21"): "Previa de Navidad 2024",
        pd.Timestamp("2025-09-20"): "Pico puntual septiembre 2025",
        pd.Timestamp("2025-08-09"): "Semana posterior a pico de agosto",
    }
    errores_top = pd.DataFrame({
        "Contexto comercial": [contexto_fechas.get(f, "Semana regular") for f in fechas_top],
        "Venta real (USD)": pred_e1.loc[fechas_top, "Venta real"],
        "Pronosticado OLS (USD)": pred_e1.loc[fechas_top, "Regresión lineal (OLS)"],
        "Pronosticado Boosting (USD)": pred_e1.loc[fechas_top, "Boosting de árboles"],
        "Ref. semana anterior (USD)": pred_e1.loc[fechas_top, "Referencia: semana anterior"],
        "Ref. año anterior (USD)": pred_e1.loc[fechas_top, "Referencia: año anterior"],
        "Desvío OLS (USD)": pred_e1.loc[fechas_top, "Regresión lineal (OLS)"] - pred_e1.loc[fechas_top, "Venta real"],
    }, index=fechas_top)
    errores_top.index.name = "Sábado de cierre"
    return errores_top


def evaluar_comparativa_y_tscv(
    datos: pd.DataFrame,
    idx_prueba: pd.DatetimeIndex,
    pred_e2: pd.DataFrame,
    pred_e4a: pd.DataFrame,
    pred_e4b: pd.DataFrame,
    variables_cal: list[str],
    variables_sin_vif: list[str],
    variables_red_fourier: list[str],
    n_splits: int = 5,
    test_size: int = 40,
) -> dict[str, Any]:
    """Evalúa los modelos seleccionados en prueba fija y en TimeSeriesSplit de 5 pliegues."""
    y_test = datos.loc[idx_prueba, "venta_neta"]
    metodos = [
        "OLS Reducido + Fourier",
        "Modelo Reducido (VIF <= 5)",
        "Regresión lineal (Base + Cal.)",
        "Boosting de árboles",
        "Referencia anual",
    ]
    predicciones_prueba = pd.DataFrame({
        "Venta real": y_test,
        "OLS Reducido + Fourier": pred_e4b["Regresión lineal (OLS)"],
        "Modelo Reducido (VIF <= 5)": pred_e4a["Regresión lineal (OLS)"],
        "Regresión lineal (Base + Cal.)": pred_e2["Regresión lineal (OLS)"],
        "Boosting de árboles": pred_e2["Boosting de árboles"],
        "Referencia anual": datos.loc[idx_prueba, "venta_hace_52_semanas"],
    }, index=idx_prueba)

    resultados_modelos = pd.DataFrame([
        resumir_metricas_modelo(nombre, y_test, predicciones_prueba[nombre]) for nombre in metodos
    ]).set_index("Modelo")

    espec_cv = {
        "Regresión lineal (Base + Cal.)": (variables_cal, construir_modelo("Regresión lineal (OLS)")),
        "Modelo Reducido (VIF <= 5)": (variables_sin_vif, construir_modelo("Regresión lineal (OLS)")),
        "OLS Reducido + Fourier": (variables_red_fourier, construir_modelo("Regresión lineal (OLS)")),
        "Boosting de árboles": (variables_cal, construir_modelo("Boosting de árboles")),
    }

    tscv = TimeSeriesSplit(n_splits=n_splits, test_size=test_size)
    registros_tscv = []
    etiquetas_pliegue_fechas = {}
    for pliegue, (idx_ent, idx_val) in enumerate(tscv.split(datos), start=1):
        y_ent_cv = datos["venta_neta"].iloc[idx_ent]
        y_val_cv = datos["venta_neta"].iloc[idx_val]
        f_ini = datos.index[idx_val[0]].strftime("%m/%Y")
        f_fin = datos.index[idx_val[-1]].strftime("%m/%Y")
        etiquetas_pliegue_fechas[f"Pliegue {pliegue}"] = f"Pliegue {pliegue}\n({f_ini} a {f_fin})"

        pred_cv = {
            nombre: clone(estimador).fit(datos[cols].iloc[idx_ent], y_ent_cv).predict(datos[cols].iloc[idx_val])
            for nombre, (cols, estimador) in espec_cv.items()
        }
        pred_cv["Referencia anual"] = datos["venta_hace_52_semanas"].iloc[idx_val].to_numpy()

        for metodo, y_hat in pred_cv.items():
            mae_cv = float(mean_absolute_error(y_val_cv, y_hat))
            registros_tscv.append({
                "Pliegue": f"Pliegue {pliegue}",
                "Método": metodo,
                "Venta real media (USD)": float(y_val_cv.mean()),
                "Pronóstico medio (USD)": float(np.mean(y_hat)),
                "Sesgo medio (USD)": float(np.mean(y_hat - y_val_cv)),
                "MAE (USD)": mae_cv,
                "MAE (% media)": mae_cv / float(y_val_cv.mean()) * 100,
                "RMSE (USD)": float(np.sqrt(mean_squared_error(y_val_cv, y_hat))),
                "R²": float(r2_score(y_val_cv, y_hat)),
            })

    df_tscv = pd.DataFrame(registros_tscv)
    resumen_tscv = (
        df_tscv.groupby("Método", sort=False)
        .agg(
            Venta_real_media=("Venta real media (USD)", "mean"),
            Pronostico_medio=("Pronóstico medio (USD)", "mean"),
            Sesgo_medio=("Sesgo medio (USD)", "mean"),
            MAE_medio=("MAE (USD)", "mean"),
            MAE_pct_medio=("MAE (% media)", "mean"),
            MAE_std=("MAE (USD)", "std"),
            RMSE_medio=("RMSE (USD)", "mean"),
            R2_medio=("R²", "mean"),
        )
        .rename(columns={
            "Venta_real_media": "Venta real media pliegues (USD)",
            "Pronostico_medio": "Pronóstico medio pliegues (USD)",
            "Sesgo_medio": "Sesgo medio (USD)",
            "MAE_medio": "MAE medio (USD)",
            "MAE_pct_medio": "MAE medio (% media)",
            "MAE_std": "Desv. MAE entre pliegues (USD)",
            "RMSE_medio": "RMSE medio (USD)",
            "R2_medio": "R² medio",
        })
    )
    return {
        "metodos_comparados": metodos,
        "predicciones_prueba": predicciones_prueba,
        "resultados_modelos": resultados_modelos,
        "df_tscv": df_tscv,
        "resumen_tscv": resumen_tscv,
        "etiquetas_pliegue_fechas": etiquetas_pliegue_fechas,
    }


def evaluar_multiubicacion(
    df: pd.DataFrame,
    variables_cal: list[str],
    variables_red_fourier: list[str],
    ubicaciones: list[str] = UBICACIONES_OPERATIVAS,
    min_semanas: int = 100,
) -> pd.DataFrame:
    """Evalúa la generalización en todas las sedes operativas con >= min_semanas tras t-52."""
    fecha = pd.to_datetime(df["date"])
    calendario = construir_calendario_minorista(df, fecha=fecha)
    registros = []

    for loc_nom in ubicaciones:
        _, dat_loc_raw = construir_todas_las_variables_semanales(df, loc_nom, fecha=fecha, calendario_minorista=calendario)
        dat_loc = dat_loc_raw.dropna(subset=variables_red_fourier + ["venta_neta"]).copy()
        if len(dat_loc) < min_semanas:
            continue

        tr_loc, te_loc = train_test_split(dat_loc, test_size=0.20, shuffle=False)
        y_tr, y_te = tr_loc["venta_neta"], te_loc["venta_neta"]
        mu_te = float(y_te.mean())

        p_ref = te_loc["venta_hace_52_semanas"]
        p_cal = construir_modelo("Regresión lineal (OLS)").fit(tr_loc[variables_cal], y_tr).predict(te_loc[variables_cal])
        p_rf = construir_modelo("Regresión lineal (OLS)").fit(tr_loc[variables_red_fourier], y_tr).predict(
            te_loc[variables_red_fourier]
        )
        p_gb = construir_modelo("Boosting de árboles").fit(tr_loc[variables_cal], y_tr).predict(te_loc[variables_cal])

        registros.append({
            "Ubicación": loc_nom,
            "Semanas prueba": len(te_loc),
            "Venta real media (USD)": mu_te,
            "Pronóstico OLS Base+Cal. (USD)": float(np.mean(p_cal)),
            "Pronóstico OLS+Fourier (USD)": float(np.mean(p_rf)),
            "Pronóstico Boosting (USD)": float(np.mean(p_gb)),
            "Pronóstico Ref. anual (USD)": float(np.mean(p_ref)),
            "MAE OLS Base+Cal. (%)": mean_absolute_error(y_te, p_cal) / mu_te * 100,
            "MAE OLS+Fourier (%)": mean_absolute_error(y_te, p_rf) / mu_te * 100,
            "MAE Boosting (%)": mean_absolute_error(y_te, p_gb) / mu_te * 100,
            "MAE Ref. anual (%)": mean_absolute_error(y_te, p_ref) / mu_te * 100,
            "R² OLS+Fourier": r2_score(y_te, p_rf),
        })

    return pd.DataFrame(registros).set_index("Ubicación")


def contrastar_semana_real(
    datos: pd.DataFrame,
    predicciones_prueba: pd.DataFrame,
    resultados_modelos: pd.DataFrame,
    retail_week: int = 6,
    retail_year: int = 2025,
) -> dict[str, Any]:
    """Contrasta Venta real vs Pronosticado en una semana específica del conjunto de prueba (6.7 Tabla 1)."""
    assert 1 <= retail_week <= 53, "La semana minorista debe estar entre 1 y 53"
    sem_real = datos[(datos["retail_year"] == retail_year) & (datos["retail_week"] == retail_week)]
    assert not sem_real.empty and sem_real.index[0] in predicciones_prueba.index, "Semana no encontrada en prueba"

    fecha_real = sem_real.index[0]
    fila_obs = sem_real.iloc[0]
    fila_pred = predicciones_prueba.loc[fecha_real]
    venta_real = float(fila_pred["Venta real"])

    orden_puntual = [
        "Regresión lineal (Base + Cal.)",
        "OLS Reducido + Fourier",
        "Modelo Reducido (VIF <= 5)",
        "Boosting de árboles",
        "Referencia anual",
    ]
    contraste = pd.DataFrame([
        {
            "Modelo": m,
            "Venta real 2025 (USD)": venta_real,
            "Pronosticado 2025 (USD)": float(fila_pred[m]),
            "Diferencia (USD)": float(fila_pred[m] - venta_real),
            "Error abs. (USD)": float(abs(fila_pred[m] - venta_real)),
            "Error semana (%)": float(abs(fila_pred[m] - venta_real) / venta_real * 100),
            "MAE histórico prueba (USD)": float(resultados_modelos.loc[m, "MAE (USD)"]),
            "Rango esperado ±MAE (USD)": (
                f"${fila_pred[m] - resultados_modelos.loc[m, 'MAE (USD)']:,.0f} a "
                f"${fila_pred[m] + resultados_modelos.loc[m, 'MAE (USD)']:,.0f}"
            ),
            "Dentro de ±MAE": "Sí" if abs(fila_pred[m] - venta_real) <= resultados_modelos.loc[m, "MAE (USD)"] else "No",
        }
        for m in orden_puntual
    ]).set_index("Modelo")

    return {
        "fecha": fecha_real,
        "t_1": float(fila_obs["venta_semana_anterior"]),
        "t_2": float(fila_obs["venta_hace_2_semanas"]),
        "t_52": float(fila_obs["venta_hace_52_semanas"]),
        "venta_real": venta_real,
        "contraste": contraste,
    }


def simular_semana_puntual(
    fecha_objetivo: pd.Timestamp,
    retail_week: int,
    entradas_rezagos: dict[str, float],
    modelos_entrenados: dict[str, tuple[Any, list[str]]],
    resultados_modelos: pd.DataFrame,
) -> dict[str, Any]:
    """Simula una semana puntual a partir de rezagos ingresados y calendario/Fourier (6.7 Tabla 2)."""
    assert 1 <= retail_week <= 53, "La semana minorista debe estar entre 1 y 53"
    fila = {
        **entradas_rezagos,
        **calcular_indicadores_calendario_fecha(fecha_objetivo),
        **calcular_armonicos_fourier(retail_week),
    }
    nueva_semana = pd.DataFrame([fila])
    predicciones = {
        nombre: float(modelo.predict(nueva_semana[cols])[0])
        for nombre, (modelo, cols) in modelos_entrenados.items()
    }
    resumen_puntual = pd.DataFrame([
        {
            "Modelo": nom,
            "Antecedente t-1 simulado (USD)": float(nueva_semana["venta_semana_anterior"].iloc[0]),
            "Antecedente t-52 simulado (USD)": float(nueva_semana["venta_hace_52_semanas"].iloc[0]),
            "Pronóstico puntual (USD)": val,
            "MAE prueba (USD)": float(resultados_modelos.loc[nom, "MAE (USD)"]),
            "MAE prueba (% media)": float(resultados_modelos.loc[nom, "MAE (% media)"]),
            "Rango esperado ±MAE (USD)": (
                f"${val - resultados_modelos.loc[nom, 'MAE (USD)']:,.0f} a "
                f"${val + resultados_modelos.loc[nom, 'MAE (USD)']:,.0f}"
            ),
            "Rango esperado ±RMSE (USD)": (
                f"${val - resultados_modelos.loc[nom, 'RMSE (USD)']:,.0f} a "
                f"${val + resultados_modelos.loc[nom, 'RMSE (USD)']:,.0f}"
            ),
        }
        for nom, val in predicciones.items()
    ]).set_index("Modelo")
    return {"nueva_semana": nueva_semana, "resumen_puntual": resumen_puntual}


def proyectar_horizonte_anual_2025(
    semanal: pd.DataFrame, fecha_corte: str = "2025-01-01"
) -> dict[str, Any]:
    """Entrena hasta el cierre de 2024 y proyecta todo 2025 en los 4 horizontes (6.8)."""
    datos_anual, vars_anual, vars_anual_fourier = construir_dataset_proyeccion_anual(semanal)
    train_anual = datos_anual.loc[datos_anual.index < fecha_corte]
    test_anual = datos_anual.loc[datos_anual.index >= fecha_corte].copy()

    mod_ols = construir_modelo("Regresión lineal (OLS)").fit(train_anual[vars_anual], train_anual["venta_neta"])
    mod_ols_fourier = construir_modelo("Regresión lineal (OLS)").fit(
        train_anual[vars_anual_fourier], train_anual["venta_neta"]
    )
    test_anual["Proyección anual (OLS)"] = mod_ols.predict(test_anual[vars_anual])
    test_anual["Proyección anual (OLS + Fourier)"] = mod_ols_fourier.predict(test_anual[vars_anual_fourier])
    test_anual["Referencia año anterior (t-52)"] = test_anual["venta_hace_52_semanas"]

    cols_proy = ["venta_neta", "Proyección anual (OLS)", "Proyección anual (OLS + Fourier)", "Referencia año anterior (t-52)"]
    mensual = test_anual.resample("ME")[cols_proy].sum()
    trimestral = test_anual.resample("QE")[cols_proy].sum()

    filas_h = []
    modelos_etq = [
        ("Proyección anual (OLS + Fourier)", "OLS + Fourier"),
        ("Proyección anual (OLS)", "OLS Base + Calendario"),
        ("Referencia año anterior (t-52)", "Referencia año anterior (t-52)"),
    ]
    for h_nom, df_h in [
        ("1. Semanal (52 semanas)", test_anual),
        ("2. Mensual (12 meses)", mensual),
        ("3. Trimestral (4 quarters)", trimestral),
    ]:
        for m_col, m_etq in modelos_etq:
            filas_h.append(metricas_horizonte_2025(h_nom, m_etq, df_h["venta_neta"], df_h[m_col]))

    for m_col, m_etq in modelos_etq:
        filas_h.append(metricas_horizonte_2025(
            "4. Anual (Total año 2025)",
            m_etq,
            pd.Series([test_anual["venta_neta"].sum()]),
            pd.Series([test_anual[m_col].sum()]),
        ))

    resumen_anual = pd.DataFrame(filas_h).set_index(["Horizonte en 2025", "Modelo"])
    return {
        "test_anual": test_anual,
        "mensual": mensual,
        "trimestral": trimestral,
        "resumen_horizontes": resumen_anual,
        "modelos_anuales": {"OLS": mod_ols, "OLS + Fourier": mod_ols_fourier},
    }


def guardar_modelo(
    modelo: Any,
    nombre_archivo: str,
    metadatos: dict[str, Any] | None = None,
    directorio: str = RUTA_ARTEFACTOS_MODELOS,
) -> Path:
    """Serializa un modelo entrenado junto con sus metadatos usando joblib."""
    destino_dir = Path(directorio)
    destino_dir.mkdir(parents=True, exist_ok=True)
    ruta = destino_dir / nombre_archivo
    joblib.dump({"modelo": modelo, "metadatos": metadatos or {}}, ruta)
    return ruta


def cargar_modelo(ruta: str | Path) -> tuple[Any, dict[str, Any]]:
    """Carga un modelo serializado con joblib y devuelve (modelo, metadatos)."""
    paquete = joblib.load(ruta)
    return paquete["modelo"], paquete.get("metadatos", {})
