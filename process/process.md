# Seguimiento del Proyecto (process/process.md)

Este documento registra el avance, control de tareas, resolución de incidencias y próximos pasos del proyecto de acuerdo con los lineamientos definidos en [`AGENTS.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/AGENTS.md).

---

## 1. Configuración del Entorno y Control de Versiones



* **Rama activa de trabajo:** `gera`; autor `gera`.
* **Nomenclatura obligatoria de commits:** `Fase <number_of_task> : <description_of_the_task>`.
* **Idioma:** Español estricto en comentarios, documentación y descripciones de celdas.

---

## 2. Progreso Actual y Pasos Completados

### Fase 0: Inicialización y Entorno de Ejecución
- [x] Lectura e incorporación de los lineamientos de trabajo y buenas prácticas de [`Gemini.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/Gemini.md).
- [x] Detección y corrección de la falta de dependencias en el kernel de Jupyter (`ModuleNotFoundError: No module named 'pandas'`).
- [x] Creación del entorno virtual aislado `.venv` con Python 3.11 (`/opt/homebrew/bin/python3.11`).
- [x] Instalación de dependencias base de análisis y visualización: `pandas` (3.0.5), `ipykernel` (7.3.0), `matplotlib` (3.11.1), `seaborn` (0.13.2), `numpy` (2.4.6).
- [x] Creación del archivo de dependencias [`requirements.txt`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/requirements.txt).
- [x] Registro del kernel `Python (.venv - Sales Revenue)` (`sales-revenue-env`) en Jupyter para su uso directo en el IDE.

### Fase 1: Carga de Datos y Limpieza Contable
- [x] Verificación del dataset transaccional unificado [`sales-revenue-jewery.ipynb`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/sales-revenue-jewery.ipynb).
- [x] Comprobación de la estructura del dataset (40 columnas, histórico 2022 a 2026, diccionario de datos en [`README.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/README.md)).
- [x] Corrección al idioma español de todos los títulos markdown y comentarios en celdas existentes que se encontraban en inglés, manteniendo intacta la estructura original de las celdas.
- [x] **Limpieza de Tarjetas de Regalo:** Identificación y exclusión de registros donde `rpt_ignored == True` (28,759 filas eliminadas, pasivos con $0 COGS).
- [x] **Limpieza de Anulaciones de Transacciones:** Identificación y exclusión de registros con `txn_type` igual a `'Reversal'` o `'Reversed'` (208 filas eliminadas: 132 Reversal y 76 Reversed).
- [x] **Consolidación del Dataset Limpio:**
  - Total de filas originales: 2,437,140.
  - Total de filas excluidas: 28,967.
  - Total de filas resultantes conservadas en `df`: 2,408,173.

### Fase 2: Corrección de Valores Atípicos (Outliers) en `return_lag_days`
- [x] **Diagnóstico de Outliers:** Identificación de valores extremos de hasta **3,225 días** (~9 años) en `return_lag_days`, generando una media distorsionada de **120.59 días** frente a una mediana real de **19 días** (el 75% ocurre en <= 98 días).
- [x] **Estrategia Seleccionada:** Recorte (*Capping / Winsorizing*) a un umbral máximo de **90 días**, correspondiente a la política comercial extendida de devoluciones y garantías en joyería.
- [x] **Justificación Contable:** Se evitó la eliminación de filas para no restar devoluciones reales ni descuadrar el cálculo acumulado de ventas netas (`net_sales`), preservando las 2,408,173 filas del dataset.
- [x] **Resultados tras el Capping:**
  - Registros de devolución procesados: 193,955 (100% conservados).
  - Media saneada: se redujo de **120.59 días** a **35.91 días**.
  - Mediana: conservada en **19.0 días**.
  - Máximo: acotado a **90.0 días**.
  - Registros topados al límite de 90 días: **49,842**.
- [x] **Incorporación de Tabla Comparativa al Notebook:** Se agregaron las celdas `outlier_comparison_md` y `outlier_comparison_code` con la tabla comparativa detallada de métricas e impacto antes vs. después.

### Fase 3: Análisis y Tratamiento de Valores Faltantes (Aplicado por **gera**)
- [x] **Diagnóstico Exhaustivo de Nulos:**
  - Evaluación integral de las 40 columnas en las 2,408,173 filas del dataset limpio.
  - Identificación de 14 columnas con datos faltantes y clasificación según naturaleza del negocio:
    - *Vacíos en Origen (100% nulos):* `item_season`, `promo_name`, `promo_amt` (no poblados en extracción POS/BigQuery; documentados para descarte analítico/ML).
    - *Nulos Estructurales (*Missing by Design*):* `return_reason` (93.56%), `return_lag_days` (91.95%), `orig_location_name` (91.76%). Nulos en ventas normales porque no existió devolución.
    - *Nulos Condicionales por Canal:* `ship_to_postal` (40.51% global; solo 1.49% nulo en web vs 94.58% nulo en tiendas presenciales).
    - *Financiero:* `markdown` (23.07% nulos; indica venta a precio de lista completo MSRP sin rebaja).
    - *Catálogo y Clientes:* `customer_id` (2.97%), `subclass1` (32.22%), `brand` (8.47%), `class` (0.13%), `department` (5 filas), `associate_id` (3 filas).
- [x] **Visualización del Perfil de Nulos:**
  - Incorporación de gráficos con `seaborn` y `matplotlib`: ranking porcentual de nulos y evidencia empírica de nulos condicionales/estructurales.
- [x] **Tratamiento e Imputación sin Pérdida de Datos:**
  - **Eliminación de Columnas 100% Nulas:** Se descartaron formalmente las 3 columnas vacías en origen (`item_season`, `promo_name`, `promo_amt`) por carecer de varianza y utilidad analítica, reduciendo el dataset de 40 a **37 columnas** (por **gera**).
  - **Variables Numéricas Restantes (`return_lag_days`, `markdown`):** Imputación con `0.0`. En `return_lag_days`, `0.0` representa 0 días de retraso para ventas ordinarias o devoluciones inmediatas; en `markdown` representa $0.00 de descuento.
  - `customer_id`: Imputación con `'CLIENTE_ANONIMO'`.
  - `brand`, `subclass1`, `class`, `department`, `associate_id`: Imputación con etiquetas explícitas (`'Sin Marca / Genérico'`, `'Sin Subclase'`, etc.).
  - `ship_to_postal`: Imputación condicional según canal (`'COMPRA_EN_TIENDA'` vs `'NO_DISPONIBLE'`).
  - `return_reason`, `orig_location_name`: Imputación condicional (`'No aplica (Venta)'` en ventas ordinarias; `'No especificado'` / `'No registrada / Misma tienda'` en devoluciones).
- [x] **Control y Balance Contable:**
  - Filas iniciales: **2,408,173** -> Filas finales: **2,408,173** (0 eliminadas, 100% conservadas).
  - Columnas iniciales: **40** -> Columnas finales: **37** (3 descartadas por ausencia absoluta).
  - Ventas Netas (`net_sales`): **$283,387,098.70 USD** (0.00 de variación respecto al balance inicial).
  - Nulos totales restantes en el dataset completo: **0**.
- [x] **Estandarización y Jerarquía de Encabezados (Enfoque A por Fases, por gera):**
  - Homogeneización de todas las celdas Markdown desde la portada hasta el EDA bajo la jerarquía de fases del proyecto (`Fase 0`, `Fase 1`, `Fase 2`, `Fase 3` y `Fase 4`).
  - Incorporación de elementos de diseño visual (bloques `> [!NOTE]`, `> [!IMPORTANT]`, `> [!TIP]`, resúmenes contextuales y tablas comparativas).

### Fase 3.5: Estandarización de `AGENTS.md` y Especificación Agent Skills (Aplicado por **gera**)
- [x] **Adopción del Estándar `AGENTS.md`:** Reestructuración integral del archivo raíz conforme al estándar del *Agentic AI Foundation* (visión general, entorno, flujo Git, reglas de notebooks, límites contables, catálogo de habilidades y definición de terminado).
- [x] **Implementación del Estándar `agentskills.io`:** Creación de la habilidad modular `exploratory-data-analysis` en `skills/exploratory-data-analysis/` con su manifiesto `SKILL.md` (metadatos YAML y guía metodológica) y referencias de consulta (`visualization_standards.md` y `retail_calendar_guide.md`).
- [x] **Consolidación Canónica en `skills/`:** Reorganización del repositorio para mantener únicamente la carpeta `skills/` en la raíz sin carpetas intermedias (`.agents/`), logrando una estructura limpia y 100% fiel a la especificación de `agentskills.io`.
- [x] **Preservación de Reglas de Negocio:** Mantenimiento estricto del flujo de ramas (`gera`), nomenclatura de commits (`Fase <n> : <desc>`), idioma español en comentarios y cuadre contable.

### Fase 3.6: Reorganización de Archivos de Seguimiento e Ideas (Aplicado por **gera**)
- [x] **Centralización en `process/`:** Traslado de [`process.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/process/process.md) e [`ideas.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/process/ideas.md) dentro de la carpeta `process/` para despejar la raíz del repositorio.
- [x] **Actualización de Rutas Globales:** Modificación de [`AGENTS.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/AGENTS.md) y de la habilidad de EDA ([`SKILL.md`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/skills/exploratory-data-analysis/SKILL.md)) para referenciar `process/process.md` e integrar `process/ideas.md` como catálogo de hipótesis analíticas de negocio.
- [x] **Limpieza de Archivos Redundantes:** Eliminación definitiva de `CLAUDE.md` y `Gemini.md` consolidando a `AGENTS.md` como fuente de verdad canónica.

### Fase 3.7: Restricción de Exclusión Mínima de `CLIENTE_ANONIMO` (Aplicado por **gera**)
- [x] **Nueva Restricción Operativa:** Se agregó en la sección 4 de [`AGENTS.md`](../AGENTS.md) y en los principios de la habilidad de EDA ([`SKILL.md`](../skills/exploratory-data-analysis/SKILL.md)) la regla de conservar por defecto las filas con `customer_id == 'CLIENTE_ANONIMO'` (2.97% del dataset).
- [x] **Alcance de la Excepción:** La exclusión solo procede en métricas por cliente (recurrencia, cohortes, RFM, concentración), sobre una vista temporal, sin modificar `df` y reportando el porcentaje de filas y de `net_sales` excluido.
- [x] **Motivo:** Evitar que la etiqueta imputada se interprete como un único cliente real, sin perder esas transacciones en el resto del análisis ni alterar el cuadre contable.

### Fase 4: Análisis Exploratorio de Datos - Bloques A y G (Aplicado por **gera**)
- [x] **Banco de Ideas del EDA:** Se definieron siete bloques de análisis (A. validación de hipótesis, B. temporalidad, C. canal y ubicación, D. devoluciones, E. producto y rentabilidad, F. clientes y geografía, G. univariado y correlaciones). En esta fase se implementaron los bloques **A** y **G**.
- [x] **4.0 Verificación de Estado y Vistas de Análisis:**
  - Configuración visual global según `visualization_standards.md` (paleta institucional y formateadores de moneda y porcentaje).
  - Máscaras y vistas auxiliares (`es_devolucion`, `es_operativa`, `ventas_fin`, `devoluciones_fin`, `aux`) que no modifican `df`.
  - Cuantificación de segmentos que distorsionan el análisis: `is_employee_sale` sin ningún valor verdadero, 40 líneas mayoristas, departamento `System` (5.37% de las líneas, 0.28% de la venta), ubicaciones no operativas (0.81% de la venta) y ventas con costo cero (10.67% de las líneas, 9.90% de la venta).
- [x] **4.1 Validación de Hipótesis del Documento de Referencia (Bloque A):**
  - Cifras de control: cuadran al centavo por **año calendario** de `date`; por `retail_year` difieren (hasta +$0.48M en 2024 por la semana 53).
  - Canal web: 63.8% global (referencia ~62%), en descenso de 68.4% (2022) a 63.9% (2025).
  - Noviembre y diciembre: entre 29.8% y 32.1% de la venta anual (referencia 32%).
  - Devoluciones: 9.0% de la venta bruta, de 7.9% (2022) a 9.2% (2025); enero entre 15.2% y 21.9%; el 27% de referencia solo se alcanza a nivel semanal (27.9%).
  - Williamsburg 15.4% vs. Boston 6.3% de tasa de devolución (referencia 17% vs. 7%).
  - Wedding Annex: 63 tickets al mes de $1,360 en el histórico; 33 tickets de $1,690 en los últimos 12 meses (referencia ~50 tickets de ~2,000 USD).
- [x] **4.2 Análisis Univariado (Bloque G):**
  - Descriptivos con percentiles y asimetría, separando ventas y devoluciones.
  - Histogramas con KDE y diagramas de caja en escala logarítmica para `gross_sales`, `net_sales`, `cogs`, `margin` y `discount_total`; distribución discreta de `qty`.
  - Participación en líneas y en venta neta de `class`, `brand`, `location_name`, `department`, `is_web` y `txn_type`.
- [x] **4.3 Matriz de Correlación (Bloque G):** Pearson y Spearman por línea de venta, Pearson por línea de devolución (con `return_lag_days`) y Pearson agregado por semana minorista y ubicación.
- [x] **Control y Balance Contable:** Filas **2,408,173**, columnas **37** y ventas netas **$283,387,098.70 USD** sin variación al cierre de la fase (verificado con `assert` en la última celda).
- [x] **Ejecución:** Notebook completo ejecutado sin errores con el kernel `sales-revenue-env` (49 celdas).

### Fase 5: Dataset Combinado con Datos Actualizados (Aplicado por **gera**)
- [x] **Comparación de Extracciones:** `utecFinalTransactionRevenue.csv` tiene las mismas 40 columnas que `transactionRevenue_combined.csv`, pero cubre 2023-01-01 a 2026-09-30 (no incluye 2022).

  En las 1,955,767 líneas comunes `net_sales` suma idéntico ($243,152,260.34).
- [x] **Diferencias en Líneas Comunes:** `markdown` cambia en 752,059 líneas (suma de -$94.05M a -$108.86M); correcciones menores en `customer_id` (1,891), `ship_to_postal` (1,767), `return_lag_days` (53), `cogs` y `margin` (24) e `is_web` (6).
- [x] **Archivo Generado:** `dataset/transactionRevenue_combined_2022-0926.csv`, con 2022 del archivo anterior (481,373 líneas, $49,774,351.74) y 2023 en adelante del archivo nuevo (1,984,983 líneas, $248,079,496.31).

  Las líneas se copiaron como texto, sin reformatear valores, y los archivos de origen no se modificaron.
- [x] **Verificación:** 2,466,356 líneas, 40 columnas, sin `line_id` duplicados, rango 2022-01-02 a 2026-09-30 y `net_sales` sin limpiar de $297,853,848.05 (antes $292,926,612.08).
- [x] **Notebook Apuntado al Dataset Nuevo:** La celda de carga lee `dataset/transactionRevenue_combined_2022-0926.csv`.
- [x] **Balance Recalculado:** Tras la limpieza contable (30,292 líneas `rpt_ignored` y 210 anulaciones excluidas) quedan **2,435,854** filas, **37** columnas y ventas netas de **$287,699,163.91 USD**.

  Antes eran 2,408,173 filas y $283,387,098.70 USD; las cifras de las fases 1 a 4 de este registro corresponden al dataset anterior.
- [x] **Cifras de Control Actualizadas:** `VENTAS_NETAS_CONTROL` y los `assert` de dimensiones del notebook, `AGENTS.md`, `skills/exploratory-data-analysis/SKILL.md` y la tabla de archivos de `README.md`.
- [x] **Texto de las Fases 1 a 3 del Notebook:** Se actualizaron los conteos de exclusión, las estadísticas de `return_lag_days` (media 120.45 días, 35.86 tras el recorte, 50,223 registros topados) y los porcentajes de nulos (`markdown` pasa de 23.07% a 19.56%).
- [x] **Ejecución:** Notebook completo ejecutado sin errores con el kernel `sales-revenue-env` (25 celdas de código), con los `assert` de cierre en verde.
- [x] **Textos Interpretativos de la Fase 4:** Se recalcularon las cifras citadas en las secciones 4.0 a 4.3 y se actualizaron las que cambiaron.

  Cambios principales: cuota web global 63.5% (antes 63.8%); comparación inicialmente calculada a 39 semanas y corregida a 38 semanas completas en la Fase 7; Wedding Annex con 32 tickets de $1,815 en los últimos 12 meses; mediana de `net_sales` por línea de venta $94.00; `markdown` presente en el 80.0% de las líneas de venta; 58,205 líneas con margen cero; correlación de `markdown` con `net_sales` de -0.52.

  Los veredictos del contraste de hipótesis no cambian.
- [x] **Cifra de Control de 2026:** Se agregó una nota en la sección 4.1.1: la referencia de $41.11M cubre enero a agosto ($41.12M en el dataset) y la diferencia de $4.31M corresponde a septiembre y a 127 líneas nuevas de agosto.
- [x] **Etiquetas de Gráficos:** Las etiquetas de 2026 pasaron de enero-agosto a enero-septiembre en la sección 4.1.2.
- [x] **Ejecución Final:** Notebook completo reejecutado sin errores con el kernel `sales-revenue-env`.

### Fase 6: Integración del EDA de Camilo - Secciones 4.4 a 4.8 (Aplicado por **gera** en la rama `camilo`)
- [x] **Revisión de los Archivos de Camilo:** Se revisaron `EDA_joyeria.ipynb` (97 celdas, 7 bloques temáticos, sin interpretaciones) y `ProyectoNotas.txt` (lista de análisis y variables nuevas propuestas).

  Sus bloques de temporalidad, canal, devoluciones, producto y clientes cubrían los bloques B a F pendientes de la Fase 4; sus bloques univariado y multivariado ya estaban cubiertos por las secciones 4.2 y 4.3.
- [x] **Adaptaciones al Integrar:**
  - Dataset combinado `transactionRevenue_combined_2022-0926.csv` en lugar de `transactionRevenue_combined.csv`.
  - Sin columnas nuevas en `df`: se usan las vistas de la sección 4.0 y una tabla de tickets por `receipt_id`.
  - Participaciones mensuales solo con años completos (2022 a 2025) y crecimiento de 2026 medido a igual semana minorista.
  - Tasa de devolución en importe (devuelto sobre venta bruta), distinguida de la proporción de líneas.
  - Tiendas físicas operativas separadas del canal web y sin pop-ups; margen porcentual solo sobre líneas con costo informado.
  - Códigos postales normalizados a cinco dígitos; motivos de devolución agrupados (el catálogo mezcla códigos vigentes y heredados).
  - Etiquetas en español, paleta institucional e imports centralizados.
- [x] **4.4 Temporalidad y Estacionalidad:** noviembre y diciembre suman el 31.4% del año; las cinco semanas pico (47 a 51) aportan entre 23.0% y 24.0%; el acumulado a la semana 38 crece 5.1% en 2026 frente a 14.9% en 2025.
- [x] **4.5 Canal y Ubicación:** ticket promedio web de $273.7 frente a $226.9 en tienda; diez de las trece tiendas físicas abrieron desde junio de 2023; Wedding Annex con ticket de $1,369.
- [x] **4.6 Devoluciones:** 6.61% de las líneas; tasa en importe de 14.5% en tienda y 5.5% en web; el 32.8% de las devoluciones de compras web se procesa en tienda; la proporción de líneas devueltas sube de 1.2% a 10.7% con el importe.
- [x] **4.7 Producto y Rentabilidad:** margen de joyería de 65.2%; marca propia con 70% frente a cerca de 50% en diseñadores externos; el margen se mantiene hasta un 20% de descuento.
- [x] **4.8 Clientes y Geografía:** exclusión documentada de `CLIENTE_ANONIMO` (2.91% de las filas, 0.84% de `net_sales`) en una vista temporal; el 36.9% de los clientes repite y genera el 68.6% de la venta.
- [x] **Control y Balance Contable:** Filas **2,435,854**, columnas **37** y ventas netas **$287,699,163.91 USD** sin variación (verificado con `assert` en la última celda).
- [x] **Ejecución:** Notebook completo ejecutado sin errores con el kernel `sales-revenue-env` (72 celdas).
- [x] **Metadatos del Kernel (commit `b4b7bd6`, por Gerardo):** La versión de Python declarada en los metadatos del notebook pasó de 3.11.16 a 3.9.6.

  El cambio afecta solo a ese campo de metadatos: no modifica celdas ni salidas, y el notebook se ejecutó con Python 3.11 del entorno `.venv`.
- [x] **Salidas del Notebook (commit `4358454`, por Gerardo):** El código y el texto de las 72 celdas no cambiaron.

  Cambiaron las salidas guardadas de 8 celdas (8, 11, 13, 20, 21, 23, 35 y 39), donde los tipos de dato pasan a mostrarse como `object` en lugar de `str`, y se vació el contador de ejecución de 17 celdas de las secciones 4.2 a 4.8, que conservan sus salidas.
- [x] **Fusión de Ramas:**
  - Primera fusión: `camilo` se fusionó en `gera` y en `main` por avance rápido (*fast-forward*), sin conflictos.
  - Pull request #1: Gerardo fusionó `gera` en `main` desde GitHub (commit de fusión `33e3177`), lo que adelantó el `main` remoto.
  - Segunda fusión: `gera` se fusionó en ese `main` actualizado con el commit de fusión `2c762ee`, sin conflictos y sin forzar el envío; después `gera` y `camilo` avanzaron hasta ese commit.

  Las tres ramas quedaron en el mismo commit, tanto en local como en el remoto.

### Fase 7: Robustez del Preprocesamiento y Comparabilidad Temporal (Aplicado por **gera**)

- [x] **Preservación de `return_lag_days`:** La columna original dejó de sobrescribirse y conserva sus valores nulos, ceros explícitos y rezagos superiores a 90 días.

  El recorte comercial se aplica únicamente en `return_lag_days_analisis`, dentro de una vista temporal de devoluciones.

- [x] **Semántica de Nulos:** Se conservaron 2,239,455 nulos estructurales globales en `return_lag_days`, incluidos 33,071 dentro de las 160,921 líneas de devolución.

  Los 12,038 ceros explícitos de devoluciones permanecen diferenciados de los nulos.

- [x] **Corrección del Diagnóstico de Rezago:** Las métricas se calculan sobre las devoluciones con rezago informado: 127,850 líneas, media original de 84.36 días, mediana de 17 días y 21,785 valores superiores a 90 días (17.04%).

- [x] **Eliminación Protegida de Columnas Vacías:** Se verificó en el CSV original y después del filtro contable que `item_season`, `promo_name` y `promo_amt` tienen cero valores informados.

  La celda ahora valida existencia y ausencia total antes de eliminarlas; una extracción futura con información detendrá el proceso en lugar de descartarla.

- [x] **Corte Temporal Único:** Todas las comparaciones interanuales utilizan la semana minorista 38, última semana de 2026 con siete fechas.

  La semana 39, con tres fechas y 499 líneas, se muestra como parcial y queda excluida de las métricas comparables.

- [x] **Entorno Reproducible:** Los metadatos del notebook vuelven a declarar Python 3.11.16 y el kernel `sales-revenue-env` (`Python (.venv - Sales Revenue)`).

- [x] **Actualización de la Habilidad EDA:** Se documentaron la conservación de nulos estructurales, la validación previa al descarte, la variable derivada de rezago y el corte semanal compartido.

- [x] **Ejecución y Control Contable:** Las 38 celdas de código del notebook se ejecutaron desde un kernel nuevo sin errores.

  Se conservaron **2,435,854 filas**, **37 columnas** y ventas netas por **$287,699,163.91 USD**, con cero variación y cero nulos no estructurales.

### Fase 8: Organización por Bloques y Revisión de Textos (Aplicado por **gera**, 20/10/2026)

- [x] **Referencia de clase:** Se revisó la organización de `EducacionProjectUTEC/Teorico/Ejemplo proyecto ML/Faltas_medicas.ipynb` como ejemplo de estructura, sin modificar ese archivo ni trasladar su contenido médico o sus instrucciones al proyecto.

- [x] **Presentación e índice:** Se incorporaron contexto, objetivo, alcance actual e índice navegable de los bloques 0 a 10.

  Los bloques de presentación, carga, validación inicial, limpieza y análisis exploratorio contienen el trabajo actual; ingeniería de variables, modelado, optimización, análisis de errores e importancia de variables quedan expresamente pendientes.

- [x] **Estructura preservada:** Se mantuvieron las 72 celdas, sus tipos, identificadores y orden; la nueva organización utiliza los encabezados de las celdas existentes.

- [x] **Revisión de textos:** Se reescribieron las 34 celdas Markdown con descripciones del propósito, la población analizada y las limitaciones de los resultados.

  Se corrigió la referencia antigua a 39 semanas por el corte de 38 y las cuotas web correspondientes; se distinguieron datos ausentes, ceros explícitos, asociaciones descriptivas y etapas todavía no desarrolladas.

- [x] **Etiquetas de presentación:** Se añadieron nombres legibles en español para variables en tablas y gráficos, sin renombrar las columnas de origen.

  Se aclararon los denominadores de rezago, tickets sin devoluciones y envíos con ZIP válido, y se identificaron los períodos parciales y la antigüedad observada de las tiendas.

- [x] **Comprobaciones estructurales:** Sintaxis de las celdas de código y enlaces de los 11 bloques verificados.

- [x] **Validación final:** Las 38 celdas de código se reejecutaron sin errores en `sales-revenue-env` con Python 3.11.16; se revisaron las etiquetas de los gráficos y se corrigió una leyenda que cubría un porcentaje.

  Los 671 valores numéricos comparados en 17 celdas con tablas coinciden con la versión anterior; se conservan **2,435,854 filas**, **37 columnas** y ventas netas por **$287,699,163.91 USD**.

**Próximos pasos:** confirmar el horizonte y la agregación del pronóstico antes de desarrollar los bloques de modelado; mantener las incidencias de extracción y costos pendientes descritas más abajo.

---

### Fase 9: Revisión de Código y Propuestas de Mejora (Aplicado por **gera**, 21/10/2026)

- [x] **Alcance:** revisión de las fases 7 y 8 frente a `main` (`bf51b02`), más los metadatos locales del notebook, mediante la habilidad `mattpocock-skills:code-review`.

- [x] **Revisión independiente:** evaluación de estándares y requisitos documentados, con resultados completos en [revision_fase_9.md](revision_fase_9.md).

- [x] **Incidencia detectada:** el cambio local selecciona `python3` y declara Python 3.9.6, en desacuerdo con `.venv` y `sales-revenue-env`; se documentó la propuesta de restauración sin modificar el notebook.

- [x] **Mejoras propuestas:** centralizar las validaciones repetidas, comparar el rezago original completo y validar el contrato de carga, incluidos los identificadores únicos.

- [x] **Verificación:** las 38 celdas de código ejecutaron sin errores en un kernel nuevo `sales-revenue-env` con Python 3.11.16; se conservaron las 72 celdas y su estructura.

  El cierre confirmó **2,435,854 filas**, **37 columnas**, **2,239,455 nulos originales del rezago** y **$287,699,163.91 USD** de ventas netas; la semana 38 mantiene el corte comparable y la 39 contiene tres fechas.

**Próximos pasos:** evaluar las propuestas del informe antes de implementarlas; completar las decisiones de extracción, costos y horizonte predictivo ya registradas.

---

### Fase 10: Centralización de las Validaciones de Nulos (Aplicado por **gera**, 21/10/2026)

- [x] **Función compartida:** se definió `validar_nulos(datos, nulos_rezago_esperados)` en la celda existente `e1b6d29c`, con parámetros explícitos y sin modificar el DataFrame recibido.

  La función comprueba la ausencia de nulos fuera de `return_lag_days`, verifica el conteo esperado del rezago y devuelve el resumen por columna.

- [x] **Tres puntos de control conservados:** las celdas `e1b6d29c`, `eda_vistas_code` y `eda_control_final` utilizan la misma función; el primer control reutiliza el resumen para evitar recorridos repetidos del dataset.

- [x] **Estructura y alcance:** se conservaron las 72 celdas, sus tipos, identificadores y orden, las salidas guardadas y los metadatos locales preexistentes.

  El commit incluye únicamente los cambios de código de esta fase y su documentación; los metadatos locales del kernel permanecen sin incorporar.

- [x] **Pruebas puntuales:** se verificó un caso válido con nulos, cero explícito y rezago superior a 90 días, sin mutaciones; se comprobó el rechazo de un nulo financiero y de aumentos o reducciones del conteo de nulos del rezago.

- [x] **Ejecución completa:** las 38 celdas de código ejecutaron sin errores en un kernel nuevo `sales-revenue-env` con Python 3.11.16 de `.venv`.

  El cierre conservó **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago** y ventas netas por **$287,699,163.91 USD**.

**Incidencia resuelta:** duplicación de las reglas de validación de nulos identificada en la Fase 9.

**Próximos pasos:** evaluar las propuestas restantes del informe: comparación completa del rezago, contrato de carga y selección del kernel.

---

### Fase 11: Objetivo Predictivo, Contrato de Carga y Confidencialidad (Aplicado por **gera**, 21/10/2026)

- [x] **Objetivo predictivo definido:** al cierre de cada semana minorista se estimarán las ventas netas de la semana siguiente por ubicación operativa, para apoyar la planificación comercial y operativa.

  La unidad futura de modelado será ubicación-semana y el objetivo conservará el efecto contable de las devoluciones válidas.

- [x] **Contrato de carga:** se validan las 40 columnas requeridas, la integridad y unicidad de `line_id`, las fechas, las categorías de `txn_type`, las columnas booleanas y los valores finitos de `net_sales` antes de limpiar la base.

  La extracción actual presenta cero columnas ausentes, cero identificadores nulos o duplicados, cero fechas o categorías inválidas y cero importes no finitos.

- [x] **Procedimiento temporal:** se documentó la agregación semanal, la separación cronológica de entrenamiento, validación y prueba, el desplazamiento de variables históricas y el ajuste del preprocesamiento únicamente con entrenamiento.

  La tabla semanal, las variables y los cortes concretos permanecen sin implementar hasta la validación del diseño.

- [x] **Confidencialidad:** el nombre de la empresa se anonimiza al cargar las columnas de marca y ubicación, antes de mostrar datos, tablas o gráficos.

  Las referencias visibles fueron sustituidas por nombres de ubicación sin prefijo y por la etiqueta `Marca propia`; el CSV de origen no se modifica.

- [x] **Entorno:** se restauraron los metadatos `sales-revenue-env`, `Python (.venv - Sales Revenue)` y Python 3.11.16.

- [x] **Verificación:** las 38 celdas de código ejecutaron en orden y sin errores; se conservaron las 72 celdas, sus identificadores y su orden.

  Los 671 valores numéricos de las 17 tablas existentes permanecen iguales. El cierre conserva **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago** y ventas netas por **$287,699,163.91 USD**.

**Alcance detenido para revisión:** no se construyeron todavía las variables históricas, la partición temporal ni los modelos.

---

### Fase 12: Tabla Semanal, Evaluación Temporal y Trazabilidad (Aplicado por **gera**, 22/10/2026)

- [x] **Tabla ubicación-semana:** se construyó una vista separada de la base contable con 247 semanas cerradas entre domingo y sábado y 2,076 combinaciones de ubicación y semana desde la primera actividad observada de cada local.

  La semana 47 de 2022 se conserva porque cubre de domingo a sábado aunque no tiene líneas en uno de sus días; la semana 39 de 2026 se excluye porque la extracción termina el miércoles.

- [x] **Ausencias diferenciadas:** dos semanas de Wedding Annex carecen de líneas y se marcan como `semana_sin_registros` sin convertirlas en ventas cero.

  La base `df` no se filtra ni se modifica para el modelado.

- [x] **Variables sin fuga:** se incorporaron rezagos de 1, 2, 4 y 13 semanas, medias móviles desplazadas, antigüedad observada, codificación cíclica de la semana y venta de la misma semana minorista del año anterior.

  La referencia estacional usa el año anterior y recurre a la semana previa cuando ese historial no existe.

- [x] **Cortes temporales comunes:** entrenamiento del 9 de enero de 2022 al 22 de marzo de 2026, validación del 29 de marzo al 21 de junio de 2026 y prueba final del 28 de junio al 20 de septiembre de 2026.

  La comparación utiliza 1,694 filas de entrenamiento, 182 de validación y 182 de prueba.

- [x] **Comparación inicial:** tres configuraciones de bosque aleatorio se evaluaron únicamente en validación mediante MAE, RMSE, WAPE y sesgo.

  `bosque_conservador` obtuvo el mejor WAPE de validación, con 15.47%, frente a 18.22% de la referencia.

- [x] **Compuerta de promoción:** el candidato seleccionado alcanzó 25.84% de WAPE en prueba y la referencia estacional 20.63%.

  El candidato no se promovió; la referencia permanece como campeón y el resultado queda visible en el notebook.

- [x] **Trazabilidad local:** cada ejecución registra parámetros, métricas, cortes, versiones, huellas de datos y código, predicciones de prueba y el artefacto del candidato en `artefactos_mlops/`.

  El directorio se excluye de Git porque contiene artefactos regenerables y modelos binarios.

- [x] **Dependencias:** se añadieron `scikit-learn`, `scipy`, `joblib` y sus dependencias al entorno y a `requirements.txt`.

- [x] **Ejecución y revisión visual:** las 38 celdas se ejecutaron desde un kernel nuevo y el gráfico final se inspeccionó a resolución completa sin etiquetas cortadas ni superpuestas.

  Se conservaron las 72 celdas, sus identificadores y su orden, además de **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago** y ventas netas por **$287,699,163.91 USD**.

**Incidencia resuelta:** una semana histórica con seis días que contienen líneas no se interpreta automáticamente como extracción parcial; el cierre del período se determina por sus límites de domingo a sábado.

**Próximos pasos:** analizar el deterioro fuera de muestra por ubicación y evento comercial, y evaluar variables adicionales solo si están disponibles al cierre de la semana pronosticada.

---

### Fase 13: Revisión de Redundancias entre AGENTS.md y Habilidades (Aplicado por **gera**, 23/10/2026)

- [x] **Alcance:** se compararon `AGENTS.md`, `skills/exploratory-data-analysis/SKILL.md` y sus dos documentos de referencia; también se consultó `process/ideas.md`.

- [x] **Duplicaciones identificadas:** la sección 1 de la habilidad repite las reglas generales de español, espaciado Markdown, estructura de celdas, balance de ventas netas y tratamiento de `CLIENTE_ANONIMO` de las secciones 3 y 4 de `AGENTS.md`.

  La regla de clientes anónimos ya enlaza a la fuente general, pero mantiene una versión abreviada de la misma política.

- [x] **Contenido complementario:** el procedimiento EDA, las comprobaciones concretas del dataset, las paletas y formatos gráficos y la explicación del calendario tienen funciones específicas; los enlaces a estos documentos y a `ideas.md` sirven para navegación y no constituyen duplicación sustancial.

- [x] **Solapamiento menor:** la guía visual reitera el idioma español al describir los títulos de gráficos, dentro de una instrucción que también aporta ubicación y tipografía.

**Incidencia y propuesta de resolución:** mantener las reglas globales en `AGENTS.md` y sustituir su repetición en la sección 1 de la habilidad por una referencia explícita a las secciones 3 y 4; conservar el procedimiento y las referencias técnicas.

La consolidación queda propuesta, sin modificar los documentos revisados, porque la tarea solicitada es una verificación.

**Validación:** revisión documental completa y comparación sin diferencias de los archivos revisados entre `gera_playground` y `gera`; `gera` ya incorporaba `main`.

El entorno `.venv` responde con Python 3.11.16; no se ejecutó el notebook porque no se modificaron código ni datos y no se recalcularon las ventas netas.

**Próximos pasos:** aplicar la consolidación si se solicita; mantener como pendiente independiente la discrepancia del calendario ya documentada en el registro de incidencias.

---

### Fase 14: Consolidación de Reglas Generales en AGENTS.md (Aplicado por **gera**, 23/10/2026)

- [x] **Cambio aprobado:** se sustituyeron las cinco reglas repetidas de la sección 1 de `skills/exploratory-data-analysis/SKILL.md` por una instrucción de consultar y aplicar las secciones 3 y 4 de `AGENTS.md`.

- [x] **Incidencia resuelta:** las reglas generales tienen una única fuente de referencia, evitando mantener versiones abreviadas que puedan divergir.

- [x] **Alcance:** se conservaron el procedimiento EDA y las guías de visualización y calendario; se consultó `process/ideas.md` y se confirmó que `gera` ya incorporaba `main`.

- [x] **Validación documental:** se comprobó que el enlace relativo resuelve a `AGENTS.md`, que existen las dos secciones referidas y que el diff no presenta errores de espacios.

No se modificaron código, notebooks ni datos; no corresponde reejecutar el análisis ni recalcular el balance contable para este cambio documental.

**Próximos pasos:** la consolidación propuesta en la Fase 13 queda completada; continúa pendiente la revisión independiente de la guía del calendario.

---

### Fase 15: Reporte de Estructura de Reglas y Habilidades (Aplicado por **gera**, 23/10/2026)

- [x] **Entregable:** se creó [el reporte de estructura](reporte_estructura_agentes_skills.md) con responsabilidades, árbol de archivos, ejemplo de aplicación y criterios de mantenimiento.

- [x] **Aclaración de alcance:** la habilidad EDA incluye validación, estadística, comparaciones e interpretación; las visualizaciones son una parte del procedimiento y cuentan con una referencia específica.

- [x] **Revisión:** se consultaron `AGENTS.md`, la habilidad y sus referencias, `ideas.md` y el historial de progreso; `gera` ya incorporaba `main`.

**Incidencias:** no se encontraron bloqueos para elaborar el reporte; se mantuvo explícita la discrepancia del calendario ya registrada, sin resolverla dentro de esta tarea documental.

**Validación:** se verificaron los enlaces locales del reporte y la ausencia de errores de espacios en el diff.

No se modificaron código, notebooks ni datos; no se reejecutó el análisis ni se recalcularon métricas contables.

**Próximos pasos:** conservar la distribución actual de responsabilidades y evaluar habilidades adicionales cuando existan procedimientos recurrentes que las justifiquen.

---

### Fase 26: Incorporar las Pruebas del Playground a la Presentación (Aplicado por **gera**, 26/10/2026)

- [x] **Entregable:** se actualizó la [presentación de ventas de joyería](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo/edit), conservando su diseño y las diapositivas existentes.

  Se incorporaron cuatro diapositivas (10 a 13) sobre el protocolo temporal de SOHO, la comparación de regresión lineal, árbol, KNN y Ridge, la validación de alpha y los aprendizajes de cada modelo; la presentación tiene ahora 14 diapositivas.

- [x] **Resultados documentados:** MAE de prueba de Ridge **$15,604.97 USD**, lineal **$15,615.03 USD**, KNN **$16,851.36 USD** y árbol **$16,960.66 USD**, sobre las mismas 39 semanas posteriores a las 155 de entrenamiento.

  Se explicitó que la ventaja de Ridge es de apenas **$10.06 USD por semana (0.064%)** y que la lineal obtiene el menor MAE promedio en los tres cortes de validación del entrenamiento.

- [x] **Trazabilidad:** las notas del presentador contienen fechas, parámetros, métricas completas, límites de interpretación y referencias a los tests 7, 9, 10, 11 y 11A de [`process/proceso_de_test.md` en el commit `1fce479` de `gera_playground`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md).

  La ejecución posterior `16b5fca` conserva las mismas fuentes de las 108 celdas y sus salidas de texto; el registro de pruebas tampoco cambió.

- [x] **Coherencia:** se actualizaron las diapositivas de modelos, resultados generales y próximos pasos para reflejar las pruebas ya realizadas y distinguir el ejercicio de SOHO del flujo de 14 ubicaciones.

  La referencia estacional conserva el liderazgo en ese flujo general; sus métricas no se comparan directamente con las del playground.

- [x] **Verificación:** lectura estructural de las 14 diapositivas y sus notas, comprobación automática sin incidencias, exportación a PDF e inspección visual de todas las páginas sin texto recortado.

  Las primeras siete diapositivas conservan una representación visual idéntica a la versión inicial.

**Incidencias y resolución:** había textos que presentaban Ridge como una prueba pendiente; se corrigieron y se aclararon las dos poblaciones de evaluación para evitar conclusiones mezcladas.

**Control del repositorio:** se consultó `process/ideas.md` y se sincronizó `gera` con `main` mediante avance rápido antes de registrar esta fase.

La tarea utiliza resultados ya verificados; no se reejecutaron modelos ni se modificaron datos, notebooks o artefactos MLOps como parte de la actualización de la presentación.

El balance documentado de **$287,699,163.91 USD** permanece como referencia; no se recalculó durante esta tarea documental.

**Próximos pasos:** cambiar un parámetro por vez en el playground, registrar cada prueba y evaluar la estabilidad en otros períodos antes de elegir un modelo definitivo.

---

### Fase 27: Rediseño Visual de la Presentación de Joyería (Aplicado por **gera**, 27/10/2026)

- [x] **Entregable:** se rediseñaron las 14 diapositivas de la [presentación existente](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo/edit), con una estética simple de manufactura y comercialización de joyería de Nueva York.

- [x] **Identidad visual:** fondo marfil `#F5F2EB`, texto verde oscuro `#263D35` y acento dorado `#A28551`; títulos Georgia y cuerpo Arial, con márgenes y jerarquías consistentes.

  La portada incorpora una ilustración técnica editable de un anillo y el cierre utiliza el fondo oscuro de la misma paleta.

- [x] **Lectura de los resultados:** las comparaciones de WAPE y MAE usan barras con origen en cero, valores explícitos y contexto de evaluación; la división temporal se muestra mediante una línea de entrenamiento y prueba.

  Se conserva la distinción entre las 14 ubicaciones del flujo general y SOHO; las barras de Ridge y la lineal reflejan su diferencia mínima sin exagerarla.

- [x] **Diagramas:** las capturas de código se sustituyeron por una ilustración de joyería y un esquema nativo de ramas Git; la estructura, el proceso y los aprendizajes se organizaron en filas, pasos y tarjetas legibles.

  Textos, cifras, gráficos, diagramas e ilustración permanecen editables en Google Slides.

- [x] **Verificación:** se comprobaron el orden y los identificadores de las 14 diapositivas, la conservación exacta de las notas del presentador y 22 cifras o fechas clave.

  El verificador estructural no encontró incidencias; se exportaron las 14 páginas a PDF y se inspeccionaron visualmente sin encontrar texto recortado ni superposiciones.

**Incidencias y resolución:** la conexión de Superdesign quedó pendiente; el usuario indicó continuar directamente en Google Slides y se aplicó el rediseño mediante sus objetos nativos.

Durante la preparación se ajustaron el nombre nativo del rectángulo y la máscara de propiedades de texto requeridos por la API, antes de aplicar las operaciones aceptadas.

**Control del repositorio:** `gera` ya incorporaba `main`; se consultó `process/ideas.md` y se registró esta fase sin modificar el notebook, los datos o los artefactos MLOps.

No se reentrenaron modelos ni se recalculó el balance contable de **$287,699,163.91 USD**, porque el alcance fue exclusivamente visual y documental.

**Próximos pasos:** mantener esta paleta y los diagramas editables al incorporar nuevas pruebas; actualizar las gráficas solo con métricas verificadas del mismo conjunto de evaluación.

---

### Fase 28: Explicar el Objetivo y la Prueba de Cada Modelo (Aplicado por **gera**, 27/10/2026)

- [x] **Entregable:** se agregaron cinco diapositivas a la [presentación de ventas de joyería](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo/edit), manteniendo la identidad visual y los elementos editables.

  La presentación contiene ahora 19 diapositivas; las nuevas aparecen en las posiciones 9 y 12 a 15, antes de las gráficas de resultados correspondientes.

- [x] **Flujo general:** se explica que la referencia estacional utiliza la misma semana del año anterior y que el bosque aleatorio combina árboles; ambos se compararon mediante WAPE en las mismas 13 semanas de prueba.

- [x] **Playground de SOHO:** se explica el propósito, la prueba y el MAE de regresión lineal, árbol de decisión, KNN y Ridge.

  La diapositiva de Ridge distingue los tres cortes de validación con alpha 0,1, 1 y 10 de la evaluación principal en prueba con alpha 1.

- [x] **Trazabilidad y límites:** las notas de las diapositivas nuevas incluyen parámetros, interpretación, cobertura limitada de eventos y referencias a los tests 7, 9, 10, 11 y 11A de [`proceso_de_test.md` en `gera_playground`, commit `1fce479`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md).

  Se aclara que las 39 semanas se reutilizaron para explorar y que los resultados de SOHO no se comparan directamente con el flujo de 14 ubicaciones.

- [x] **Verificación:** se comprobó el orden de las 19 diapositivas, el texto y las cinco notas nuevas, así como la conservación de las otras 13 notas originales.

  El verificador estructural no encontró incidencias y se inspeccionaron visualmente las 19 páginas exportadas a PDF; las primeras ocho conservaron una representación idéntica a la versión anterior.

**Incidencias y resolución:** una nota anterior todavía presentaba Ridge como pendiente; se actualizó para reflejar los modelos ya probados y distinguir los dos alcances.

Se corrigieron los encabezados de las cinco diapositivas nuevas después de detectar coincidencias de texto en reemplazos globales; el orden se estableció con movimientos individuales y se verificó nuevamente.

**Control del repositorio:** `gera` ya incorporaba `main` y se consultó `process/ideas.md`; no se modificaron el notebook, los datos ni los artefactos MLOps.

No se reentrenaron modelos ni se recalculó el balance contable de **$287,699,163.91 USD**, porque se utilizaron resultados ya documentados.

**Próximos pasos:** registrar y presentar futuras pruebas con el mismo esquema: objetivo, qué se hizo, resultado y límites de la comparación.

---

### Fase 29: Objetivo, Boosting y Métricas para el Alcance 2022–2025 (Aplicado por **gera**, 27/10/2026)

- [x] **Presentación del usuario:** se partió de sus 11 diapositivas actuales, conservando sus eliminaciones y la diapositiva que dejó preparada para Boosting.

  Se redactó el objetivo general y se añadió una diapositiva de métricas; la [presentación](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo/edit) contiene ahora 12 diapositivas editables.

- [x] **Alcance temporal:** exclusivamente fechas de transacción de 2022 a 2025, con 2026 fuera de esta evaluación.

  Se actualizaron las notas, el protocolo y las cantidades que todavía correspondían al período anterior; se retiraron las antiguas 155/39 semanas y los resultados de esa ventana.

- [x] **Descriptivos del recorte:** lectura de solo consulta del CSV, con las exclusiones contables habituales, que obtuvo **2.103.340 líneas** y **USD 242.277.286,76** en ventas netas.

  La cuota web es **65,2272 %** y la participación media de noviembre y diciembre sigue siendo **31,3668 %** en 2022–2025.

- [x] **Propuesta de modelos:** regresión lineal y `GradientBoostingRegressor`, que permite practicar árboles sucesivos e interacciones entre historial y calendario; comparación con las mismas semanas y variables.

  Se revisó documentación oficial de scikit-learn para boosting, métricas y validación temporal; los parámetros iniciales y el entrenamiento quedan planteados como trabajo pendiente.

- [x] **Métricas:** MAE como criterio principal, RMSE como complemento y WAPE y sesgo como apoyo, con definiciones, unidades y límites en las notas del presentador.

- [x] **Registro:** se creó [el documento de alcance y criterios](alcance_modelado_2022_2025.md), que fija la vista temporal, las variables, el protocolo 80/20 y los siguientes pasos.

- [x] **Verificación:** se comprobaron el orden, la numeración de las 12 diapositivas, los textos y las notas, la ausencia de fechas o métricas antiguas visibles y la revisión estructural sin incidencias.

  Se exportaron las 12 páginas a PDF y se inspeccionaron visualmente sin encontrar texto recortado ni superposiciones.

**Incidencia y resolución:** el texto ya decía 2022–2025, pero los totales y la cuota web incluían 2026; se recalcularon y se documentó el denominador temporal correcto.

**Integridad:** la base original sigue conciliando **USD 287.699.163,91** y **2.435.854 líneas**; el recorte deja fuera **USD 45.421.877,15** y **332.514 líneas** de 2026 sin eliminar transacciones del archivo ni modificar `df` del notebook.

**Control del repositorio:** se consultó `process/ideas.md` y se confirmó que `main` estaba incorporado; el registro se guarda en `gera` y luego se restablece la rama de trabajo `gera_playground`.

**Próximos pasos:** adaptar las vistas y la preparación del notebook a 2022–2025, entrenar lineal y boosting con validación temporal y registrar las nuevas métricas; el entrenamiento y sus resultados no forman parte de esta actualización de la presentación.

---

### Fase 30: Revisar la Indicación Docente sobre Boosting y Métricas (Aplicado por **gera**, 28/10/2026)

- [x] **Revisión del estado actual:** se comprobó la presentación de 12 diapositivas y la definición de alcance registrada en la Fase 29, que ya fija 2022–2025, regresión lineal y Gradient Boosting como propuesta pendiente de entrenamiento.

- [x] **Adecuación del modelo:** se confirmó que Gradient Boosting satisface la comparación supervisada de regresión y que el bosque aleatorio histórico corresponde a otra técnica de ensamble.

  `GradientBoostingRegressor` está disponible en scikit-learn 1.9.1 de `.venv`; no hay una implementación de boosting en el notebook revisado de `gera_playground`.

- [x] **Métricas:** se ratificó MAE como medida principal en USD y RMSE para dar mayor peso a fallos grandes, con WAPE y sesgo como apoyo y R² como indicador adicional.

  Se contrastaron las definiciones con documentación oficial y se registró el límite de WAPE al comparar períodos con tendencias o volúmenes diferentes.

- [x] **Variables y corte:** se verificaron las cinco entradas del ejercicio semanal y la exclusión de importes contemporáneos de la semana objetivo; se conserva el protocolo cronológico 80/20 del alcance ya documentado.

  Se aclaró que el primer año aporta historial y que reservar 2025 completo como prueba sería un diseño alternativo que todavía no se ejecutó.

- [x] **Registro:** se amplió [el documento de alcance](alcance_modelado_2022_2025.md) con la revisión metodológica y sus fuentes.

**Incidencias y resolución:** la rama abierta conserva el playground histórico y difiere del alcance nuevo ya documentado en `gera`; se revisaron ambas fuentes y se utilizó una carpeta temporal de Git para registrar esta revisión en `gera` sin cambiar la rama abierta del usuario.

**Validación:** lectura del notebook, comprobación de la disponibilidad y firma de Gradient Boosting en `.venv`, lectura actual de la presentación y comprobación del diff documental.

No se reentrenaron modelos, no se modificó la presentación y no se recalcularon los datos ni el balance contable de **USD 287.699.163,91**.

**Próximos pasos:** preparar la vista semanal 2022–2025, ejecutar la comparación temporal entre lineal, boosting y referencia, y completar las métricas con los resultados obtenidos.
### Fase 17: Regresión Lineal Básica en la Sección 6 (Aplicado por **gera**, 25/10/2026)

- [x] **Rama:** se mantuvo `gera_playground` por indicación del usuario y se integraron los cambios de `main` antes de comenzar.

- [x] **Referencia de clase:** se consultó `Hospital_LOS_Prediction_CLASE1.ipynb` y se adaptó su secuencia de preparación, separación 80/20, ajuste, predicción y métricas.

  El ejercicio utiliza `LinearRegression` de scikit-learn para simplificar el ajuste con `statsmodels.OLS` mostrado en clase; no requiere nuevas dependencias.

- [x] **Ejercicio editable:** se agregaron las secciones 6.1 a 6.5 para predecir ventas semanales de una ubicación, inicialmente `SOHO`, usando la venta de la semana anterior.

  Se puede cambiar `UBICACION_RL`, añadir `venta_hace_2_semanas` a `VARIABLES_RL` y modificar los importes de una predicción manual.

- [x] **Partición y alcance:** `train_test_split(test_size=0.20, shuffle=False)` reserva las semanas más recientes para prueba y utiliza las anteriores para entrenamiento.

  Las ventas se agregan de domingo a sábado; las semanas parciales y las filas sin el historial requerido se excluyen únicamente de la vista del ejercicio, con sus conteos visibles.

  Se conservan las devoluciones y las compras anónimas; las semanas sin registros no se imputan con cero.

- [x] **Lectura del resultado:** se muestran intercepto, coeficientes, MAE, RMSE y R² de entrenamiento y prueba, una comparación entre valores reales y predichos y un gráfico del período de prueba.

  La evaluación simula una semana por vez, usando ventas previas ya observadas; la prueba exploratoria no se presenta como evaluación final después de ajustar variables con sus resultados.

- [x] **Integración:** las importaciones se agregaron a la celda inicial y se conservaron los identificadores, tipos y orden relativo de las 74 celdas existentes.

  Se añadieron diez celdas para intercalar el ejercicio bajo el bloque 6 y continuar después con el texto y código del flujo avanzado; el código previo de preparación y bosque aleatorio permanece igual.

- [x] **Verificación:** las 45 celdas de código ejecutaron sin errores en un kernel nuevo `sales-revenue-env` con Python 3.11 de `.venv`.

  Se comprobaron la separación cronológica, la proporción 80/20, los rezagos y las predicciones finitas con una y dos variables históricas.

  Se verificó el gráfico con fechas numéricas, sin etiquetas cortadas, y se guardaron las salidas del ejercicio; el código modificado del gráfico se volvió a ejecutar de forma puntual.

  El ejemplo de `SOHO` conserva 246 semanas utilizables: 196 para entrenamiento y 50 para prueba, del 18/10/2025 al 26/09/2026.

  En prueba obtiene MAE de **$20,414.25 USD**, RMSE de **$26,189.08 USD** y R² de **0.0662**; este ajuste básico deja gran parte de la variación sin explicar.

  La base conserva **2,435,854 filas**, **37 columnas**, **$287,699,163.91 USD** en ventas netas, los mismos nulos y todas las compras anónimas.

**Incidencia resuelta:** el bloque 6 contenía únicamente la explicación del flujo avanzado, sin un ejemplo básico ejecutable de regresión lineal para experimentar.

**Próximos pasos:** explorar otras ubicaciones y comparar una o dos variables históricas; reservar una evaluación temporal independiente si se selecciona una configuración para uso real.

---

### Fase 18: Comparación con la Misma Semana del Año Anterior (Aplicado por **gera**, 25/10/2026)

- [x] **Variable estacional:** se incorporó `venta_anio_anterior` al ejercicio básico de regresión lineal de la sección 6.

  La variable une `retail_year` y `retail_week` de cada semana objetivo con la misma semana minorista del año previo; no utiliza un desplazamiento fijo de 52 filas y conserva la alineación cuando existe un año de 53 semanas.

- [x] **Configuración del ejercicio:** el modelo utiliza por defecto `venta_semana_anterior` y `venta_anio_anterior` para predecir las ventas netas semanales de `SOHO`.

  `venta_hace_2_semanas` permanece disponible para experimentar y la predicción manual admite las tres variables sin modificar `df`.

- [x] **Comparación homogénea:** la evaluación muestra la regresión y la referencia que copia directamente la misma semana del año anterior sobre exactamente las mismas 39 semanas de prueba.

  La regresión obtuvo MAE de **$15,994.29 USD**, RMSE de **$21,398.12 USD** y R² de **0.1284**.

  La referencia anual obtuvo MAE de **$18,121.61 USD**, RMSE de **$22,541.30 USD** y R² de **0.0328**.

  La regresión reduce el MAE en **$2,127.32 USD**, equivalente a **11.7%**, frente a usar únicamente el valor del año anterior.

- [x] **Cobertura temporal:** quedan 194 semanas con ambos antecedentes disponibles; 155 se usan para entrenamiento, desde el 7 de enero de 2023 al 27 de diciembre de 2025, y 39 para prueba, desde el 3 de enero al 26 de septiembre de 2026.

  Estas métricas no se comparan directamente con el experimento anterior de 49 semanas, porque la disponibilidad del antecedente anual cambia la población evaluada.

- [x] **Verificación:** el notebook ejecutó sin errores hasta la sección 6.5 en un kernel nuevo `sales-revenue-env`.

  Se comprobó para cada fila que `venta_anio_anterior` corresponde al mismo par de semana minorista y año menos uno, además de la separación cronológica, predicciones finitas y coincidencia de índices entre métodos.

  La base conserva **2,435,854 filas**, **37 columnas** y ventas netas por **$287,699,163.91 USD**.

**Incidencia resuelta:** la primera regresión solo utilizaba rezagos consecutivos y no representaba directamente la estacionalidad anual de las ventas.

**Próximos pasos:** comparar las configuraciones de una semana, dos semanas y antecedente anual sobre una única población común antes de seleccionar variables para una evaluación independiente.

---

### Fase 19: Documento de Proceso de Test (Aplicado por **gera**, 25/10/2026)

- [x] **Registro consolidado:** se creó [`proceso_de_test.md`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md) con el protocolo, las métricas y las conclusiones de los tres experimentos de regresión lineal y de la referencia anual.

- [x] **Comparabilidad:** el documento identifica qué resultados utilizan períodos diferentes y establece que los próximos candidatos deben evaluarse sobre las mismas 194 filas y 39 semanas de prueba del Test 3.

- [x] **Indicadores propuestos:** se documentaron Navidad, San Valentín y Día de la Madre como variables binarias conocidas antes de la semana objetivo.

  Cada indicador se probará por separado antes de combinarse, usando las semanas propuestas en `process/ideas.md` como hipótesis iniciales que deben validarse contra las fechas reales.

- [x] **Criterios de avance:** el Test 3 queda como referencia aprendida, con MAE de $15,994.29 USD, RMSE de $21,398.12 USD y R² de 0.1284 sobre las 39 semanas de 2026.

  La referencia que copia la misma semana del año anterior conserva un MAE de $18,121.61 USD sobre esas mismas semanas.

- [x] **Reutilización:** se añadió una plantilla para registrar variables, períodos, métricas, resultado por evento, conclusión y decisión de cada nueva prueba.

**Incidencias:** ninguna; esta fase documenta resultados existentes y el procedimiento de pruebas futuras sin modificar el notebook ni recalcular el modelo.

**Próximos pasos:** implementar el indicador de Navidad como Test 4 y compararlo con el Test 3 sobre la misma población.

---

### Fase 20: Indicadores de Eventos en la Regresión Lineal (Aplicado por **gera**, 25/10/2026)

- [x] **Indicadores agregados:** se incorporaron `es_navidad`, `es_san_valentin` y `es_dia_madre` a la sección 6 del notebook.

  Los indicadores utilizan las semanas minoristas 47 a 51, 6 y 18, respectivamente, y se calculan antes de entrenar el modelo.

- [x] **Comparación homogénea:** se evaluaron el modelo sin eventos, cada indicador por separado, los tres combinados y la referencia anual sobre las mismas 194 filas y 39 semanas de prueba.

  El modelo sin indicadores conserva un MAE de **$15,994.29 USD**.

  San Valentín obtiene el menor MAE general, **$15,544.93 USD**, una mejora de **$449.36 USD por semana (2.8%)**.

  El modelo con los tres indicadores obtiene MAE de **$15,615.03 USD**, RMSE de **$20,852.56 USD** y R² de **0.1723**.

- [x] **Cobertura visible:** el notebook muestra 15 semanas de Navidad, 3 de San Valentín y 3 de Día de la Madre en entrenamiento.

  En prueba hay 0, 1 y 1 semanas, respectivamente.

  Por esta cobertura limitada, las mejoras se consideran exploratorias y no validan todavía el efecto de cada evento.

- [x] **Predicción editable:** la sección 6.5 permite elegir una semana minorista y calcula automáticamente los tres indicadores para una predicción manual.

- [x] **Registro de pruebas:** [`proceso_de_test.md`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md) documenta los tests 4 a 7, sus métricas, cobertura, interpretación y decisión.

- [x] **Verificación:** el notebook ejecutó desde un kernel limpio `sales-revenue-env` hasta la sección 6.5 sin errores.

  Se comprobaron las fórmulas binarias, la separación cronológica, la alineación anual, la igualdad de índices entre configuraciones y las predicciones finitas.

  La base conserva **2,435,854 filas**, **37 columnas** y ventas netas por **$287,699,163.91 USD**.

**Incidencia identificada:** la prueba termina el 26 de septiembre de 2026 y no contiene Navidad; San Valentín y Día de la Madre aparecen una sola vez cada uno.

**Próximos pasos:** usar ventanas temporales sucesivas que incluyan más ocurrencias de cada evento y verificar las semanas propuestas contra las fechas comerciales reales antes de seleccionar un modelo.

---

### Fase 21: Revisión de Resultados de Indicadores y Modelo Avanzado (Aplicado por **gera**, 25/10/2026)

- [x] **Regresión lineal con indicadores:** San Valentín obtiene el menor MAE general, **$15,544.93 USD**, frente a **$15,994.29 USD** del modelo sin indicadores.

  La mejora es de **$449.36 USD por semana (2.8%)**, pero la prueba contiene una sola semana de San Valentín, una de Día de la Madre y ninguna de Navidad.

  El resultado se conserva como exploratorio y no justifica todavía seleccionar los indicadores como configuración final.

- [x] **Modelo avanzado en validación:** el bosque conservador obtiene WAPE de **15.47%**, frente a **18.22%** de la referencia estacional.

- [x] **Modelo avanzado en prueba:** el bosque conservador empeora a **25.84%** de WAPE, mientras la referencia obtiene **20.63%**.

  El MAE del bosque es **$24,892.74 USD**, frente a **$19,873.34 USD** de la referencia, y su RMSE sube a **$74,950.42 USD**, frente a **$51,810.46 USD**.

- [x] **Localización del deterioro:** el candidato mejora el WAPE en 5 de 14 ubicaciones y reduce el error absoluto en 82 de 182 filas.

  `Web Warehouse` concentra aproximadamente el 56.1% de la venta neta de prueba y registra WAPE de **28.48%** con el candidato, frente a **20.34%** con la referencia.

  Los mayores errores del candidato aparecen en `Web Warehouse` durante las semanas minoristas 31 y 32; las semanas 26 y 32 presentan el mayor deterioro agregado frente a la referencia.

**Decisión:** mantener la referencia estacional como modelo campeón; no promover el bosque ni elegir todavía una configuración de indicadores por los resultados actuales.

**Próximos pasos:** aplicar validación temporal con ventanas sucesivas, evaluar un tratamiento específico para `Web Warehouse` sin excluir sus ventas y revisar los patrones comerciales de las semanas 26 a 32.

---

### Fase 22: Black Friday por Año con Prueba en 2025 (Aplicado por **gera**, 25/10/2026)

- [x] **Protocolo:** se agregó un experimento en la sección 6 que entrena una tendencia lineal con Black Friday de 2022–2024, prueba con 2025 y ajusta otro modelo con 2022–2025 para estimar 2026.

  Cada fila representa el total de un evento anual: tres observaciones de entrenamiento y una de prueba.

- [x] **Alcance editable:** SOHO y solo el viernes por defecto; `PERIODO_BF = 'semana'` permite comparar la semana de domingo a sábado.

  Las fechas se calculan por evento, porque Black Friday 2024 pertenece a la semana minorista 48 y los otros tres eventos históricos a la 47.

- [x] **Resultado del viernes:** para 2025 se predicen **$34,922.11 USD**, frente a **$26,852.70 USD** reales; el error absoluto es **$8,069.41 USD (30.05%)**.

  La referencia que repite 2024 obtiene un error de **36.49%**.

  Tras ajustar con los cuatro años conocidos, la estimación para el viernes de 2026 es **$24,431.51 USD**, todavía sin resultado real para evaluar.

- [x] **Comprobación semanal:** para 2025 se predicen **$111,125.11 USD**, frente a **$113,738.20 USD** reales, con error de **2.30%**; se documenta como otro objetivo y no como evidencia de mejora del pronóstico del viernes.

- [x] **Registro:** los tests 8 y 8S, fechas, referencias, estimaciones y límites se agregaron a [`proceso_de_test.md`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md).

- [x] **Verificación:** ejecución de carga, limpieza, preparación y nuevas celdas en un kernel limpio `sales-revenue-env`, con comprobación de ambas opciones, fechas exactas, agregaciones y ajuste independiente del pronóstico de prueba.

  Se conservaron las 84 celdas previas, sus fuentes y su orden; se añadieron seis celdas sin nuevas importaciones.

  La base mantiene **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago** y **$287,699,163.91 USD** en ventas netas.

  Los tres artefactos MLOps que ya estaban modificados al comenzar permanecen intactos y fuera del commit de esta tarea.

**Incidencias y resolución:** la fecha de Black Friday cambia de semana minorista; se alinea por fecha del evento y 2026 se conserva como dato ausente, nunca como venta cero.

**Próximos pasos:** decidir si el objetivo comercial es el viernes o toda su semana y ampliar la evidencia temporal antes de confiar en el pronóstico; evitar seleccionar modelos por una sola observación de prueba.

---

### Fase 23: Árbol de Decisión como Comparación de la Regresión (Aplicado por **gera**, 25/10/2026)

- [x] **Segundo modelo:** se añadió `DecisionTreeRegressor` a las importaciones iniciales y un ejercicio con profundidad máxima de 3, mínimo de 10 semanas por hoja y semilla 42.

  El árbol aprende tres niveles y siete grupos finales; los parámetros se fijaron antes de evaluar, sin búsqueda sobre la prueba.

- [x] **Comparación común:** el árbol y la regresión lineal utilizan las mismas cinco variables, las mismas 155 semanas de entrenamiento y las mismas 39 semanas de prueba de SOHO.

  Las celdas nuevas muestran MAE de entrenamiento y prueba, RMSE y R² de prueba, una lectura del cambio de error y el gráfico de ambos modelos frente a las ventas reales.

- [x] **Resultado:** la regresión obtiene MAE de prueba de **$15,615.03 USD** y el árbol **$16,960.66 USD**.

  El árbol aumenta el error promedio en **$1,345.63 USD por semana (8.6%)**; su menor error de entrenamiento no se mantiene en prueba.

- [x] **Registro:** se documentó el Test 9 en [`proceso_de_test.md`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md), con el protocolo, parámetros, métricas, referencia anual y límites de interpretación.

- [x] **Verificación:** las nuevas celdas y sus dependencias de carga, limpieza, preparación y regresión se ejecutaron en un kernel limpio `sales-revenue-env`.

  Se comprobaron variables e índices comunes, separación temporal, cantidad de filas utilizadas por el árbol, profundidad, tamaño de hojas, métricas, predicciones finitas y conservación de las matrices originales.

  Se mantienen **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago**, los clientes anónimos y **$287,699,163.91 USD** de ventas netas.

  Las 90 celdas previas conservan su orden; solo se amplió la importación inicial y se agregaron cuatro celdas con el ejercicio.

**Incidencias y resolución:** el notebook tenía ejecuciones y una edición local previas del usuario; se conservaron en el archivo de trabajo y se separaron de los cambios incorporados al commit de esta fase.

**Decisión y próximos pasos:** la regresión sigue siendo la mejor de estas dos alternativas en el ejercicio de SOHO; mantener el árbol para experimentar y usar otra evaluación temporal antes de seleccionar un modelo definitivo.

---

### Fase 24: KNN para Practicar con Semanas Parecidas (Aplicado por **gera**, 25/10/2026)

- [x] **Tercer modelo:** se añadió `KNeighborsRegressor` con cinco vecinos y pesos uniformes, precedido por `StandardScaler` dentro de un `Pipeline`.

  Las importaciones están centralizadas y la escala se aprende solo con el entrenamiento.

- [x] **Comparación común:** se reutilizaron las cinco variables, las 155 semanas de entrenamiento y las 39 semanas de prueba de SOHO para comparar regresión lineal, árbol y KNN.

  Se agregaron una tabla de métricas, un gráfico del MAE y una explicación automática del resultado.

- [x] **Resultado:** KNN obtiene MAE de **$16,851.36 USD**, RMSE de **$24,003.53 USD** y R² de **-0.0968** en prueba.

  KNN se equivoca **$1,236.34 USD más por semana (7.9%)** que la regresión lineal en este período.

- [x] **Práctica:** `VECINOS_KNN` permite cambiar k y una celda muestra qué semanas históricas utiliza el modelo para predecir el ejemplo de la sección 6.5.

- [x] **Registro:** se añadió el Test 10 a [`proceso_de_test.md`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md), con configuración, resultados y límites de interpretación.

- [x] **Verificación:** notebook completo ejecutado en un kernel limpio `sales-revenue-env`, con sus escrituras del flujo avanzado aisladas en una carpeta temporal.

  Se comprobaron el ajuste de escala, las predicciones mediante distancias independientes, el promedio de vecinos, las métricas, las matrices originales y el gráfico generado.

  Se conservan **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago**, los clientes anónimos y **$287,699,163.91 USD** de ventas netas.

  Se añadieron seis celdas con resultados guardados y se preservaron las 94 celdas previas, salvo la ampliación de las importaciones iniciales.

**Incidencias y resolución:** los archivos de campeón, experimentos y predicciones tenían cambios previos; se aislaron las escrituras de validación y se comprobó que esos archivos permanecieran intactos.

**Decisión y próximos pasos:** Regresión lineal tiene el menor MAE de los tres en esta ventana; mantener el ejercicio para aprender y usar validación temporal dentro del entrenamiento para elegir k antes de una evaluación nueva.

---

### Fase 25: Aprender Regularización con Ridge en el Playground (Aplicado por **gera**, 25/10/2026)

- [x] **Ejercicio guiado:** se agregó Ridge con `ALPHA_RIDGE = 1.0`, escalado dentro de un `Pipeline` y explicaciones breves sobre regularización y el efecto de alpha.

  Las importaciones permanecen centralizadas y se mantiene `gera_playground` por indicación del usuario.

- [x] **Aprender observando:** una tabla compara los pesos de Ridge y la regresión lineal con las mismas variables escaladas; ambas fórmulas se aplican al ejemplo editable de la sección 6.5.

- [x] **Validación temporal:** se compararon alpha 0.1, 1 y 10 contra la lineal en tres cortes dentro de las 155 semanas de entrenamiento, reajustando la escala en cada corte.

  La tabla muestra las fechas, tamaños y MAE de cada corte; la búsqueda no utiliza las 39 semanas de prueba ni cambia automáticamente el alpha del ejercicio principal.

- [x] **Resultado en prueba:** Ridge obtiene MAE de **$15,604.97 USD**, frente a **$15,615.03 USD** de la lineal, una reducción de apenas **$10.06 USD por semana (0.064%)**.

  La lineal tiene mejor MAE promedio en validación (**$17,712.15 USD**) que Ridge con alpha 1 (**$17,846.53 USD**); la ventaja de la prueba no se mantiene entre períodos.

- [x] **Registro:** se documentaron los tests 11 y 11A en [`proceso_de_test.md`](https://github.com/geramargonzalez/sales-revenue-datascience/blob/1fce479/process/proceso_de_test.md), incluidas las cuatro configuraciones de validación y los aprendizajes.

- [x] **Verificación:** ejecución completa en un kernel limpio `sales-revenue-env`, comprobación independiente de las ecuaciones de Ridge y de todos los cortes con NumPy, preservación de los modelos anteriores e inspección visual del gráfico.

  Se mantienen **2,435,854 filas**, **37 columnas**, **2,239,455 nulos del rezago**, los clientes anónimos y **$287,699,163.91 USD** de ventas netas.

  Se agregaron ocho celdas y se guardaron sus resultados, preservando las 100 anteriores salvo la ampliación de importaciones.

**Incidencias y resolución:** el entrenamiento contiene un salto entre semanas utilizables; se muestran las fechas reales de los cortes y se documenta que tienen igual cantidad de observaciones, sin exigir idéntica duración calendario ni imputar ventas.

Las escrituras de la ejecución completa se aislaron en una carpeta temporal y los 12 archivos existentes de artefactos MLOps se conservaron intactos.

**Decisión y próximos pasos:** usar el playground para cambiar un parámetro por vez, anticipar su efecto y registrar lo aprendido; conservar ambos modelos sin interpretar la pequeña diferencia de prueba como una mejora estable.

---

### Fase 31: Concentrar el modelado en regresión lineal y boosting (Aplicado por **gera**)

- Se integró el trabajo del playground en `gera` y se conservó el historial de ambas ramas en este registro.

- Se retiraron del notebook las pruebas de KNN, Ridge, árbol individual, bosque aleatorio y Black Friday, junto con sus artefactos regenerables y el registro independiente de pruebas antiguas.

- Se implementó Gradient Boosting de árboles y se comparó con regresión lineal y una referencia anual, con partición cronológica 80/20 y una ubicación configurable.

- El alcance predictivo utiliza semanas completas de 2022 a 2025; la base contable completa y las transacciones anónimas permanecen intactas.

- La ejecución completa en el kernel `sales-revenue-env` terminó sin errores y confirmó 2.435.854 filas, 37 columnas y ventas netas de USD 287.699.163,91.

- En SOHO se entrenó con 124 semanas (enero de 2023 a mayo de 2025) y se evaluó con 31 semanas (mayo a diciembre de 2025): MAE de USD 16.086,07 para regresión lineal, USD 18.117,46 para boosting y USD 22.475,46 para la referencia anual; los RMSE respectivos fueron USD 19.796,57, USD 23.187,71 y USD 28.146,89.

- Los resultados corresponden a una sola ubicación y ventana; no demuestran cuál modelo generaliza mejor en todas las tiendas.

- Pendiente: evaluar otras ubicaciones y ventanas cronológicas, y seleccionar parámetros solo dentro del entrenamiento.

### Fase 32: Revisar el enfoque semanal de series temporales (Aplicado por **gera**)

- Se revisó la agregación semanal, los rezagos, los cortes cronológicos y la comparación de regresión lineal y boosting implementados en la Fase 31.

- El ejercicio utiliza datos de 2022 a 2025 y pronostica una semana por vez con la venta anterior ya observada; la prueba actual es una única ventana de SOHO.

- Se documentó que el historial de 2022 alimenta el rezago anual, que el resultado no es un pronóstico simultáneo de varias semanas y que faltan validación con ventanas sucesivas, análisis de estacionalidad y revisión de semanas sin registros.

- Se consultó la documentación de scikit-learn sobre variables rezagadas y validación temporal y se actualizó el documento de alcance.

- No se modificaron código ni datos; sigue vigente la ejecución completa y el control contable de la Fase 31.

- Próximos pasos: validar ventanas dentro del entrenamiento, contrastar referencias semanales y evaluar otras ubicaciones antes de seleccionar configuraciones.

### Fase 33: Diagnóstico de sesgo en los pronósticos (Aplicado por **gera**)

- Se reprodujo de forma independiente la preparación semanal de SOHO y los dos modelos de la Fase 31 con la misma partición de 31 semanas de prueba.

- Con error definido como predicción menos venta real, la regresión lineal presenta sesgo medio de USD -847,92 (-0,83 % de las ventas reales agregadas), con 17 semanas sobreestimadas y 14 subestimadas.

- Boosting presenta sesgo medio de USD +3.209,69 (+3,13 %), con 19 semanas sobreestimadas y 12 subestimadas; el 09/08 y el 27/12 de 2025 figuran entre las mayores sobreestimaciones.

- Ambos resultados corresponden a una ubicación y una ventana; no se atribuyó causalidad a los errores ni se ajustó el modelo usando la prueba.

- Próximos pasos: medir el sesgo en ventanas cronológicas de validación, examinar errores por temporada y evaluar rezagos y corrección de sesgo aprendida únicamente con datos previos.

- No se modificaron los cambios del usuario en el notebook ni se alteraron las transacciones.

### Fase 34: Actualizar la Presentación con R² y LightGBM (Aplicado por **gera**, 29/10/2026)

- [x] **Cambio solicitado:** se incorporó R² junto con MAE y RMSE y se eliminó WAPE de todos los textos y notas de la [presentación](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo/edit).

  El sesgo se conserva como control auxiliar, respetando la fila que seguía en la diapositiva del usuario.

- [x] **Modelo de boosting:** se unificaron objetivo, fichas, pies y próximos pasos con **LightGBM**, mediante `lightgbm.LGBMRegressor`.

  El nombre se verificó en la documentación oficial y coincide con la etiqueta LightGBM que el usuario ya había incorporado.

- [x] **Interpretación de R²:** se explica la comparación con la media, que 1 es ideal, que puede ser negativo y que no representa un porcentaje de aciertos.

- [x] **Trazabilidad:** se corrigieron las notas que todavía proponían `GradientBoostingRegressor` y se distinguieron sus resultados históricos de la futura evaluación de LightGBM.

  Se actualizó [el documento de alcance](alcance_modelado_2022_2025.md) con la decisión vigente, manteniendo el registro histórico anterior.

- [x] **Verificación:** se comprobó el mismo orden de las 12 diapositivas, la ausencia de WAPE en textos y notas y la coherencia de R² y LightGBM en las cinco diapositivas afectadas.

  Las otras siete diapositivas conservaron exactamente sus objetos y notas; las cifras descriptivas del recorte no cambiaron.

  El verificador estructural no encontró incidencias; se exportaron las 12 páginas a PDF y se inspeccionaron visualmente, incluido el ajuste del acento dorado de la nueva fila R².

**Incidencias y resolución:** el usuario había retirado la fila de WAPE, pero quedaban menciones en pies y notas, y el pie del modelo todavía nombraba el estimador anterior; se corrigieron esas referencias sin reponer la fila eliminada.

**Control del repositorio:** se consultó `process/ideas.md` y se confirmó que `main` estaba incorporado; el registro se preparó en una carpeta de trabajo aislada de `gera`, conservando la rama `camilo` del directorio original.

No se modificaron el notebook ni las dependencias, no se entrenó LightGBM y no se recalcularon las transacciones o el balance contable de **USD 287.699.163,91**.

**Próximos pasos:** implementar LightGBM y evaluarlo junto con la lineal y la referencia en las mismas semanas, registrando MAE, RMSE, R² y el sesgo auxiliar.

---

### Fase 35: Proponer Descriptivos de Columnas para la Diapositiva de Datos (Aplicado por **gera**, 29/10/2026)

- [x] **Revisión solicitada:** se calcularon descriptivos sencillos de las columnas del recorte 2022–2025 para proponerlos antes de agregar contenido a la presentación.

- [x] **Resultados:** la mediana de `net_sales` en 1.968.539 líneas de venta es **USD 91,80**; las 134.801 líneas de devolución representan **6,4089 %** de las 2.103.340 líneas del período.

  `net_sales` no contiene nulos y se confirmó que `item_season`, `promo_name` y `promo_amt` están completamente vacías dentro de ese recorte.

- [x] **Interpretación:** se distingue una línea de venta de un ticket y el porcentaje de líneas devueltas de una tasa sobre importes.

- [x] **Validación:** lectura del CSV por bloques con las exclusiones contables habituales, sin excluir clientes anónimos; se reconciliaron las 2.103.340 líneas y **USD 242.277.286,76** del recorte y las 2.435.854 líneas y **USD 287.699.163,91** de la base completa.

  Se registraron los descriptivos en [el documento de alcance](alcance_modelado_2022_2025.md), se consultó `process/ideas.md` y se confirmó que `gera` ya incorporaba `main`.

**Incidencias y resolución:** la solicitud se refiere a estadísticas exploratorias de columnas; se sustituyó la propuesta inicial de describir la agregación semanal por cifras concretas del período correcto.

No se modificaron la presentación, el notebook ni el CSV.

**Próximos pasos:** esperar la elección del usuario antes de añadir uno o dos descriptivos a la diapositiva 3.

---

### Fase 36: Incorporar Descriptivos de Columnas a la Diapositiva 3 (Aplicado por **gera**, 29/10/2026)

- [x] **Cambio aprobado:** se incorporaron a «03 · Datos y preparación» los tres descriptivos calculados en la Fase 35: **USD 91,80** de mediana por línea de venta, **6,4 %** de líneas de devolución y **3 columnas** completamente vacías excluidas.

- [x] **Diseño:** se agregó una franja de tres indicadores usando los cuadros y estilos nativos de la diapositiva, conservando los totales, la tipografía y los motivos de joyería.

- [x] **Trazabilidad:** se ampliaron las notas con las 1.968.539 líneas de venta, las 134.801 de devolución sobre 2.103.340 líneas del recorte y los nombres de las tres columnas vacías.

  Se distingue la mediana por línea del ticket promedio y la proporción de líneas de devolución de una tasa sobre importes.

- [x] **Verificación:** lectura estructural de las 12 diapositivas, cifras y orden conservados, comprobación automática sin incidencias, exportación a PDF e inspección visual de la diapositiva 3 sin recortes.

  Las otras 11 diapositivas conservan exactamente sus objetos y notas y su representación visual es idéntica a la última revisión.

**Incidencias:** no se encontraron bloqueos ni fue necesario modificar las cifras verificadas en la Fase 35.

**Control del repositorio:** se consultó `process/ideas.md` y se confirmó que `gera` ya incorporaba `main`; no se modificaron el CSV ni el notebook ni se reentrenaron modelos.

El balance de **USD 287.699.163,91** corresponde al control validado en la Fase 35; no se recalculó durante esta edición de la presentación.

**Próximos pasos:** mantener los denominadores y el período 2022–2025 cuando se actualicen estos descriptivos.

---

### Fase 37: Resumir el EDA en una Diapositiva (Aplicado por **gera**, 29/10/2026)

- [x] **Revisión:** se contrastaron los análisis realizados en el bloque 4 del notebook y las hipótesis de `process/ideas.md`, distinguiendo análisis existentes de propuestas pendientes.

- [x] **Cambio aplicado:** se agregó una única diapositiva, «04 · Análisis exploratorio / Qué exploramos antes de predecir», después de Datos y preparación en la [presentación de ventas](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo).

  El resumen contiene cuatro preguntas: **cuándo se vende** (meses, semanas y estacionalidad), **dónde se vende** (web, tiendas y ubicaciones), **qué se vende** (productos, descuentos y margen) y **cómo se compra** (recompras, devoluciones, motivos y plazos).

- [x] **Diseño:** se duplicó el ejemplo nativo de cuatro renglones `estructura_0`, conservando tipografía, colores, formas editables y motivos de joyería; se ajustó la numeración a las 13 diapositivas sin cambiar su orden relativo previo.

- [x] **Alcance y trazabilidad:** las notas vinculan cada resumen con las secciones 4.1–4.8 e incluyen los análisis de nulos, extremos y correlaciones ya realizados.

  Se distingue el histórico del EDA, que llega a septiembre de 2026, del recorte 2022–2025 usado para las cifras y el objetivo actual de la presentación; esta slide no incorpora cifras de otro período ni resultados nuevos.

  Se aclaran en las notas las limitaciones de costos cero, clientes anónimos, recurrencia y canal de procesamiento de devoluciones.

- [x] **Verificación:** lectura estructural final con 13 diapositivas, una sola incorporación, orden y numeración comprobados y diagnóstico automático sin incidencias.

  Las 12 diapositivas previas conservan sus contenidos, geometría y notas; solo se modificaron sus números de encabezado y pie cuando correspondía.

  Se exportó una vez a PDF y se inspeccionaron la diapositiva nueva y la vista conjunta de las 13 páginas, sin recortes ni problemas de legibilidad.

**Control del repositorio:** `gera` ya incorpora `main`; no se modificaron el CSV, el notebook ni los modelos y no fue necesario reejecutarlos.

El balance de **USD 287.699.163,91** corresponde al control validado en la Fase 35; no se recalculó durante esta edición de la presentación.

**Próximos pasos:** mantener el resumen alineado con los análisis efectivamente ejecutados y validar LightGBM antes de incorporar resultados del modelo.

---

### Fase 38: Agregar la Estacionalidad de Devoluciones en Enero (Aplicado por **gera**, 29/10/2026)

- [x] **Verificación del dato:** se revisó el EDA existente y se recalcularon, mediante lectura por bloques del CSV, los importes y líneas de devolución por mes calendario del recorte 2022–2025.

  Enero tiene la mayor tasa de devolución sobre venta bruta: **17,533 %**, con USD 2.698.324,40 devueltos sobre USD 15.390.142,68 de venta bruta de líneas de venta.

  Se distingue esa tasa de una mayoría de devoluciones: enero reúne el 10,968 % de las líneas y diciembre registra más líneas e importe devuelto.

- [x] **Cambio aplicado:** se agregó a la diapositiva 5 la frase **«Enero: mayor tasa de devoluciones, 17,5 % de la venta bruta.»**, conservando los dos indicadores existentes y el diseño de joyería.

- [x] **Trazabilidad:** las notas del presentador y `process/alcance_modelado_2022_2025.md` incorporan período, definición, numerador, denominador y la distinción entre tasa y cantidad.

- [x] **Verificación visual y estructural:** la presentación mantiene sus 13 diapositivas y su orden; solo se agregó un cuadro nativo y se ampliaron las notas de la diapositiva 5.

  El diagnóstico automático no reportó incidencias y la exportación a PDF confirmó legibilidad sin recortes; las otras 12 imágenes son idénticas a las previamente inspeccionadas.

**Control del repositorio y datos:** se consultó `process/ideas.md` y `gera` ya incorporaba `main`.

Se confirmaron nuevamente **2.103.340 líneas y USD 242.277.286,76** en 2022–2025, y **2.435.854 líneas y USD 287.699.163,91** en la base completa, sin modificar el CSV, el notebook ni los modelos.

**Próximos pasos:** conservar explícito el denominador al presentar tasas de devolución.

---

### Fase 39: Exclusión del Año 2026 en el Análisis Exploratorio (EDA) (Aplicado por **gera**, 31/10/2026)

- [x] **Alcance temporal 2022–2025 en la sección 4.0:** se definió la vista analítica temporal `df_eda` (`date >= '2022-01-01'` y `date < '2026-01-01'`) con **2.103.340 líneas** y **USD 242.277.286,76** de `net_sales`, sin modificar la base contable consolidada `df` (**2.435.854 líneas**, **37 columnas**, `net_sales = $287,699,163.91 USD`).

  Se reportan explícitamente las **332.514 líneas (13,65 %)** y **USD 45.421.877,15 (15,79 % de `net_sales`)** de 2026 que quedan fuera de la vista exploratoria.

- [x] **Actualización integral de tablas, gráficos y narrativas (secciones 4.1 a 4.8):** se recalcularon todas las vistas derivadas (`ventas`, `devoluciones`, `operativa`, `tickets_venta`, `clientes_identificados`), tablas descriptivas, correlaciones, series temporales, indicadores por canal y tienda, devoluciones, catálogo y clientes exclusivamente sobre los cuatro años completos 2022–2025.

  Se actualizaron los títulos, etiquetas y celdas markdown de interpretación para reflejar el período 2022–2025 y los cuatro años completos, eliminando el corte parcial de 38 semanas de 2026 y la tienda de Seattle (cuya apertura ocurre en 2026).

  En la sección 4.8 se mantuvo la exclusión temporal de `CLIENTE_ANONIMO` únicamente para las métricas por cliente, reportando el **2,83 % de las filas** y el **0,83 % de `net_sales`** excluidos dentro del período 2022–2025.

- [x] **Incidencias resueltas:** se corrigió un carácter erróneo (`ß`) introducido en la celda 38 (`eda_hipotesis_metricas`) que provocaba `SyntaxError`, y se restauraron los metadatos del notebook al kernel `sales-revenue-env` (Python 3.11.16) para evitar el fallo de `boxplot(..., orientation='horizontal')` bajo Python 3.9.

  Se preservó la serie `fecha` sobre el `df` completo para mantener la compatibilidad con el Bloque 6 de modelado, utilizando `fecha_eda` dentro del Bloque 4.

- [x] **Verificación y cuadre contable:** se ejecutó el notebook completo de principio a fin en `.venv` (`jupyter-execute --inplace --kernel_name=sales-revenue-env`) con 0 errores en las 89 celdas, preservando intactos los identificadores y el orden de las celdas y confirmando al cierre `df.shape == (2_435_854, 37)` y `net_sales == $287,699,163.91 USD`.

**Próximos pasos:** mantener sincronizado el alcance 2022–2025 entre el EDA, el modelado predictivo y la presentación ejecutiva.

### Fase 40: Incorporación del Histórico 2018–2021 desde BigQuery (Aplicado por **gera**, 02/11/2026)

- [x] **Origen de los datos:** la tabla `migrationdatanetsuite.bigQueryToNetsuite.transaction_revenue` solo contiene datos desde 2023, por lo que el histórico se extrajo de su tabla de origen `flat_SalesReceipt`, que cubre desde noviembre de 2015.

  Se aplicó el mismo mapeo de 40 columnas de `documentation/query.sql`; los conteos de `flat_SalesReceipt` coinciden exactamente con `transaction_revenue` en 2023, 2024 y 2025.

- [x] **Script de extracción:** se creó [`scripts/extraer_historico_bigquery.py`](../scripts/extraer_historico_bigquery.py), que recibe un rango de fechas y escribe el CSV con el mismo formato que la exportación existente (booleanos en minúscula, decimales sin ceros sobrantes, nulos vacíos).

  Se validó extrayendo el 15/03/2022 y comparando contra el CSV actual: encabezado idéntico, mismas 814 filas y mismos valores en todas las columnas salvo `markdown`, que BigQuery recalculó después de la extracción original (ver decisión pendiente sobre `markdown` de 2022).

- [x] **Archivos generados en `dataset/` (no versionados):**
  - `transactionRevenue_2018-2021.csv`: **1.045.686 líneas** entre el 02/01/2018 y el 31/12/2021, con **USD 104.474.905,95** de `net_sales` brutas.
  - `transactionRevenue_combined_2018-0926.csv`: unión del tramo 2018–2021 con `transactionRevenue_combined_2022-0926.csv`, con **3.512.042 líneas** y **USD 402.328.754,00** de `net_sales` brutas.

- [x] **Verificación y cuadre contable:**

  | Año | Líneas | `net_sales` (USD) |
  | :--- | ---: | ---: |
  | 2018 | 172.037 | 19.095.350,79 |
  | 2019 | 231.816 | 23.537.309,12 |
  | 2020 | 262.023 | 23.764.549,88 |
  | 2021 | 379.810 | 38.077.696,16 |
  | 2022–2026 (sin cambios) | 2.466.356 | 297.853.848,05 |

  Los `line_id` son únicos en el archivo combinado y ningún `receipt_id` aparece en ambos tramos.

  El tramo 2022–2026 conserva exactamente las líneas y las ventas netas brutas del archivo anterior; el notebook no se modificó y sigue cargando `transactionRevenue_combined_2022-0926.csv`, por lo que el balance `net_sales = $287,699,163.91 USD` tras la limpieza no cambia.

- [x] **Incidencia de acceso:** la credencial de `gcloud` registrada como `ryan@netsuiteconsultingrp.com` devolvía tokens de otra cuenta y los nuevos inicios de sesión quedaban revocados de inmediato; la extracción se realizó con credenciales ADC (`gcloud auth application-default login`).

**Próximos pasos:** decidir si el notebook pasa a cargar `transactionRevenue_combined_2018-0926.csv`, lo que exige recalcular el balance contable de referencia y revisar el alcance temporal del EDA y del modelado.

---

### Fase 41: Actualización Integral del Notebook al Histórico 2018–2026 y Alcance 2018–2025 (Aplicado por **gera**, 02/11/2026)

- [x] **Carga, contrato y limpieza contable (Bloques 1 a 3):** se actualizó [`sales-revenue-jewery.ipynb`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/sales-revenue-jewery.ipynb) para cargar `dataset/transactionRevenue_combined_2018-0926.csv` (**3.512.042 filas** y **40 columnas**, del 02/01/2018 al 30/09/2026).

  Se incorporó la categoría `'Deposit'` (presente en el tramo 2018–2021) a `tipos_transaccion_esperados` en el contrato de carga y en el mapeo categórico del EDA.

  Tras excluir **30.622** filas con `rpt_ignored == True` y **264** anulaciones (`Reversal`/`Reversed`), la base contable consolidada `df` conserva **3.481.156 filas**, **37 columnas** y **`net_sales = $392,170,429.26 USD`** (**USD 104.471.265,35** de 2018–2021 más **USD 287.699.163,91** intactos de 2022–2026).

- [x] **Análisis Exploratorio de Datos sobre 2018–2025 (Bloque 4):** se redefinió la vista `df_eda` (`date >= '2018-01-01'` y `date < '2026-01-01'`), reuniendo **3.148.642 líneas** y **USD 346.748.552,11** de ventas netas en los ocho años calendario completos (excluyendo las **332.514 líneas** y **USD 45.421.877,15** de 2026 sin alterar `df`).

  Se recalcularon y actualizaron las tablas, gráficos, paletas de ocho años (2018–2025) y síntesis interpretativas en todas las secciones (4.0 a 4.8), manteniendo la exclusión temporal de `CLIENTE_ANONIMO` únicamente en la sección 4.8 (**2,88 %** de las filas y **0,78 %** de `net_sales` del período).

- [x] **Preparación y modelado con mayor historia en 2018–2025 (Bloques 5 y 6):** al ampliar la ventana a `2018–2025`, `SOHO` pasa de 288.494 a **333.848 líneas** y de 155 a **220 semanas utilizables** (**176 semanas de entrenamiento** del 23/01/2021 al 22/02/2025 y **44 semanas de prueba** del 01/03/2025 al 27/12/2025).

  Con más semanas de entrenamiento, el error en prueba de `SOHO` se reduce tanto en `LinearRegression` (`MAE = $15,123.17`, `RMSE = $18,635.74`, `R² = 0.21`) como en `GradientBoostingRegressor` (`MAE = $16,463.72`, `RMSE = $21,195.09`, `R² = -0.02`) frente a la ventana anterior.

- [x] **Incidencias resueltas:** en la celda 78 (`rl_preparacion`), el sábado `2022-01-01` (feriado de Año Nuevo y cierre de la semana minorista 52 de 2021) no tenía transacciones propias aunque la semana sí registró ventas del 26 al 31 de diciembre de 2021; se resolvió asignando la clave minorista semanal con `.resample('W-SAT').last()`.

- [x] **Verificación y control de cierre:** se ejecutó el notebook completo en `.venv` (`sales-revenue-env`) con 0 errores en las 89 celdas, preservando su estructura e identificadores y validando en el Bloque 10 `df.shape == (3_481_156, 37)` y `net_sales == $392,170,429.26 USD`.

**Próximos pasos:** evaluar si en el Bloque 6 se mantiene una ubicación configurable (`SOHO`, `Williamsburg` con 347 semanas o `Web Warehouse` con 361 semanas) o se pasa a un panel conjunto de todas las tiendas operativas.

---

### Fase 42: Evaluación del Modelo con Williamsburg en 2018–2025 (Aplicado por **gera**, 02/11/2026)

- [x] **Cambio de ubicación en el Bloque 6.1:** se configuró `UBICACION_RL = 'Williamsburg'` en la celda 78 (`rl_preparacion`), tienda con historial continuo desde el 02/01/2018.

  En el período 2018–2025, `Williamsburg` reúne **372.281 líneas** y alcanza **348 semanas utilizables** (**278 semanas de entrenamiento** del 19/01/2019 al 17/08/2024 y **70 semanas de prueba** del 24/08/2024 al 27/12/2025, abarcando dos cierres de cuarto trimestre completos).

- [x] **Resultados de evaluación en prueba (70 semanas):**
  - `LinearRegression`: `MAE = $12,756.07 USD`, `RMSE = $18,655.71 USD`, `R² = 0.41`.
  - `GradientBoostingRegressor`: `MAE = $13,711.67 USD`, `RMSE = $19,493.42 USD`, `R² = 0.35`.
  - Referencia anual (`venta_anio_anterior`): `MAE = $19,876.54 USD`, `RMSE = $24,747.34 USD`, `R² = -0.04`.

- [x] **Verificación y control contable:** se ejecutó el notebook completo en `.venv` (`sales-revenue-env`) con 0 errores en las 89 celdas, preservando intacta la base contable `df` (`3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`).

**Próximos pasos:** definir si se conserva `Williamsburg` como ejemplo principal de tienda física o si se amplía a un panel multi-tienda.

---

### Fase 43: Incorporación de Indicadores de Tendencia y Calendario Comercial en el Modelo (Aplicado por **gera**, 02/11/2026)

- [x] **Nuevos indicadores históricos y de calendario en el Bloque 6:** se amplió la matriz `X` en la celda 78 (`rl_preparacion`) con tres antecedentes de tendencia/estacionalidad (`venta_semana_anterior`, `media_movil_4s`, `venta_hace_52_semanas`) y seis indicadores específicos de eventos comerciales (`es_black_friday`, `es_previa_navidad`, `es_cierre_navidad`, `es_san_valentin`, `es_dia_madre`, `es_post_evento`).

  El rezago exacto de 52 semanas (`364` días antes) evita el desfase de una semana en diciembre provocado por el año minorista 2024 de 53 semanas, mientras que `es_previa_navidad`, `es_cierre_navidad` y `es_post_evento` separan el pico máximo previo al 24 de diciembre de la caída posterior a cada feriado.

- [x] **Impacto en las métricas de prueba (`Williamsburg`, 69 semanas de prueba del 07/09/2024 al 27/12/2025 sobre 275 de entrenamiento):**
  - `LinearRegression`: `MAE = $10,395.74 USD` (`-18.5 %` respecto a la Fase 42), `RMSE = $14,449.47 USD` (`-$4,206.24 USD`), **`R² = 0.66`** (sube desde `0.41`).
  - `GradientBoostingRegressor`: `MAE = $12,833.26 USD`, `RMSE = $17,670.96 USD` (`-$1,822.46 USD`), **`R² = 0.48`** (sube desde `0.35`).
  - Referencia anual (`venta_hace_52_semanas`): `MAE = $16,873.40 USD`, `RMSE = $20,821.99 USD`, `R² = 0.28` (sube desde `-0.04` al corregir el desfase de 53 semanas).

- [x] **Verificación y control contable:** se ejecutó el notebook completo de principio a fin en `.venv` (`sales-revenue-env`) con 0 errores en las 89 celdas, preservando intactos los identificadores y el orden de las celdas y confirmando al cierre `df.shape == (3_481_156, 37)` y `net_sales == $392,170,429.26 USD`.

**Próximos pasos:** evaluar si se incorporan estos nuevos indicadores y resultados en la presentación ejecutiva o se extienden al resto de las tiendas operativas.

---

### Fase 44: Proyección de Año Completo (52 Semanas) en el Bloque 6.5 (Aplicado por **gera**, 02/11/2026)

- [x] **Modelo directo a 52 semanas en la sección 6.5:** se incorporó en las celdas 85 (`rl_experimento_md`) y 86 (`rl_experimento`) la proyección simultánea de las **52 semanas de 2025** en `Williamsburg`, entrenando únicamente con datos hasta el cierre de 2024 y sin utilizar ventas observadas de 2025.

  Para evitar el efecto bola de nieve de una proyección recursiva semana a semana, se utiliza `venta_52s_ajustada` (venta de hace 52 semanas ponderada por el pulso de cierre del año anterior), `media_movil_4s_hace_52s` y los seis indicadores de calendario comercial.

- [x] **Resultados sobre el año 2025 completo (`Williamsburg`):**
  - **Total anual 2025:** venta real de **`$3,679,703.90 USD`** frente a **`$3,673,816.21 USD`** proyectados (**`-0.16 %`** de diferencia acumulada en el año).
  - **Horizonte semanal (`52` semanas):** `MAE = $12,697.10 USD`, `RMSE = $16,675.29 USD`, **`R² = 0.56`**.
  - **Horizonte mensual agregado (`12` meses):** `MAE = $36,174.16 USD`, `RMSE = $42,272.24 USD`, **`R² = 0.69`**.

- [x] **Verificación y control contable:** ejecución completa en `.venv` (`sales-revenue-env`) con 0 errores en las 89 celdas, preservando intactos los identificadores y confirmando al cierre `df.shape == (3_481_156, 37)` y `net_sales == $392,170,429.26 USD`.

**Próximos pasos:** decidir si se incorpora la lámina o comparativa de proyección anual (52 semanas / 12 meses) en la presentación ejecutiva.

---

### Fase 45: Compatibilidad del gráfico de caja (Aplicado por **gera**, 02/11/2026)

- [x] Se sustituyó `orientation='horizontal'` por `vert=False` en la distribución financiera para permitir su ejecución con versiones de Matplotlib que no admiten `orientation`.

- [x] El cambio afecta únicamente la representación del gráfico y no modifica las transacciones ni el cálculo de ventas netas.

- [x] Se ejecutó la celda completa con datos sintéticos en Matplotlib 3.9.4 y en el entorno virtual del proyecto con Matplotlib 3.11.1; ambas ejecuciones finalizaron sin errores. La versión 3.11 emite una advertencia de obsolescencia para `vert`.

- [x] Próximo paso: volver a ejecutar la celda en el kernel activo; se recomienda seleccionar `sales-revenue-env` para utilizar el entorno previsto del proyecto.

---

### Fase 46: Incorporación Integral de Series Temporales en EDA, Ingeniería de Variables y Modelado (Aplicado por **gera**, 02/11/2026)

- [x] **Series temporales en el Análisis Exploratorio (Sección 4.4, celdas 54, 59 y 60):**
  - **Crecimiento interanual homologado con `ly_date_key` (2019–2025):** se cruzó cada fecha de `df_eda` con su par equivalente del año previo (`cobertura_ly_pct` de `98.9 %` a `100.0 %`), obteniendo variaciones de `+23.7 %` (2019), `+0.8 %` (2020), `+61.2 %` (2021), `+30.7 %` (2022), `+13.3 %` (2023), `+12.8 %` (2024) y `+14.0 %` (2025).
  - **Descomposición semanal (416 semanas completas 2018–2025):** separación en tendencia (media móvil simétrica $2 \times 52$), estacionalidad de 52 semanas y residuo, cuantificando una fuerza de tendencia $F_T = 0.664$ y una fuerza estacional $F_S = 0.721$.
  - **Funciones de Autocorrelación (ACF) y Autocorrelación Parcial (PACF) hasta 56 semanas (recursión de Durbin-Levinson):** se verificó significancia estadística al 95 % ($\pm 0.096$) en $t-1$ ($\text{ACF} = 0.823$, $\text{PACF} = 0.823$), $t-4$ ($\text{ACF} = 0.405$) y $t-52$ ($\text{ACF} = 0.720$, $\text{PACF} = 0.320$).

- [x] **Ingeniería de características temporales en el Bloque 6.1 (`semanal_rl`, celda 81):**
  - Se conservó intacto `VARIABLES_RL` y se amplió a 18 predictores en `VARIABLES_SERIES_RL` incorporando ventanas móviles multi-escala sin fuga de datos (`media_movil_8s`, `media_movil_12s`), volatilidad reciente (`volatilidad_4s`), impulso de corto frente a mediano plazo (`impulso_4s_12s`) y armónicos de Fourier de 52 semanas (`fourier_sin_1`, `fourier_cos_1`, `fourier_sin_2`, `fourier_cos_2`).

- [x] **Modelos de series temporales y validación cruzada temporal (`TimeSeriesSplit`) en el Bloque 6.4 (celdas 86, 87 y 89):**
  - **SARX + Fourier (`StandardScaler` + `Ridge` ajustados solo en entrenamiento):** alcanza el mejor resultado en las 69 semanas de prueba de `Williamsburg` con **`MAE = $10,332.94 USD`**, **`RMSE = $13,691.94 USD`** (`-$757.53 USD` frente a `LinearRegression`) y **`R² = 0.69`** (sube desde `0.66`).
  - **Holt-Winters aditivo ($m = 52$ semanas, calibrado en entrenamiento con `scipy.optimize.minimize`):** obtiene `MAE = $14,468.14 USD`, `RMSE = $20,474.08 USD` y `R² = 0.31` ($\alpha = 0.379, \beta = 0.0019, \gamma = 0.617$), superando a la referencia anual (`R² = 0.28`) pero evidenciando la ventaja de incluir variables exógenas de feriados comerciales.
  - **Validación cruzada temporal (`TimeSeriesSplit` de 5 pliegues cronológicos de 40 semanas):** **SARX + Fourier** lidera también en validación cruzada con `MAE medio = $12,379.86 USD` (`Desv. MAE = $3,025.79 USD`), `RMSE medio = $17,422.07 USD` y `R² medio = 0.36` (frente a `$12,533.12 USD` y `R² = 0.34` de `LinearRegression`).

- [x] **Proyección de año completo 2025 (52 semanas) con armónicos de Fourier en el Bloque 6.5 (celdas 90, 91 y 92):**
  - **Horizonte semanal (52 semanas de 2025):** **SARX + Fourier** reduce el `MAE` de `$12,696.52 USD` a **`$12,082.95 USD`**, el `RMSE` de `$16,674.98 USD` a **`$15,519.89 USD`** y eleva el **`R²` de `0.56` a `0.62`**.
  - **Horizonte mensual agregado (12 meses de 2025):** **SARX + Fourier** reduce el `MAE` de `$36,174.14 USD` a **`$30,598.89 USD`** (`-15.4 %`), el `RMSE` de `$45,520.54 USD` a **`$42,409.18 USD`** y eleva el **`R²` de `0.69` a `0.73`**.

- [x] **Verificación y control contable:** ejecución íntegra de las 95 celdas en `.venv` (`sales-revenue-env`, Python 3.11.16) con 0 errores y validación final en la celda 94 (`df.shape == (3_481_156, 37)` y `net_sales == $392,170,429.26 USD`).

---

### Fase 47: Creación del Documento Validador de Series Temporales y Proyección Anual (Aplicado por **gera**, 02/11/2026)

- [x] **Documento validador en `process/`:** se creó [`validador_series_temporales_y_proyeccion_anual.md`](validador_series_temporales_y_proyeccion_anual.md) con el respaldo metodológico y de auditoría de los modelos semanales y anuales implementados en [`sales-revenue-jewery.ipynb`](../sales-revenue-jewery.ipynb).

- [x] **Contenido documentado:**
  - Control contable de partida y validación estadística de series temporales en el EDA (`ly_date_key`, $F_T = 0.664$, $F_S = 0.721$, ACF y PACF).
  - Catálogo completo de variables utilizadas por cada modelo (`VARIABLES_RL` de 9 variables, `VARIABLES_SERIES_RL` de 18 variables, univariados y `VARIABLES_ANUAL_RL` / `VARIABLES_ANUAL_SERIES` de 8 y 12 variables).
  - Conteo exacto de registros de entrenamiento y prueba en el esquema semanal (`275` / `69` semanas y los 5 pliegues de `TimeSeriesSplit`) y en el esquema anual (`241` semanas de 2020–2024 frente a las `52` semanas / `12` meses de 2025).
  - Procedimiento en 6 pasos de la proyección anual directa a 52 semanas, tabla comparativa frente al pronóstico semanal táctico y análisis estadístico de ausencia de *overfitting* y de compensación de errores semanales de signo opuesto al agregar al nivel mensual y anual.

---

### Fase 48: Mapas Geográficos de Envíos Web en la Sección 4.8 (Aplicado por **gera**, 07/11/2026)

- [x] **Reemplazo de gráficos de barras geográficos por mapas en la celda 78 (Sección 4.8):** se conservó el panel izquierdo de recurrencia de clientes (`axes[0]`) y se sustituyeron los dos paneles de barras horizontales (`axes[1]` y `axes[2]`) por representaciones cartográficas en `matplotlib`, sin añadir dependencias externas ni alterar la celda inicial de importaciones.

- [x] **Mapa de importe web por gran región postal (`axes[1]`):** sobre la silueta continental de Estados Unidos se graficaron las 10 regiones postales (primer dígito del ZIP, `0` a `9`) con burbujas proporcionales a su participación sobre el importe web sin devoluciones con ZIP válido y resaltado en azul primario (`#1E3A8A`) para las tres regiones principales (`1 · NY, PA` con `25.4%`, `9 · Pacífico` con `24.0%` y `0 · Noreste` con `12.2%`).

- [x] **Mapa de los 15 principales códigos postales web en Nueva York (`axes[2]`):** dado que los 15 códigos postales de mayor importe web pertenecen íntegramente a Manhattan y Brooklyn, se representaron los contornos de ambos distritos con las ubicaciones geográficas exactas de los 15 códigos ZIP, destacando `10013 SoHo ($3.5M)` y `11249 Williamsburg ($3.3M)`.

- [x] **Verificación visual y contable:** se ejecutó la celda en `.venv` (`sales-revenue-env`) verificando tamaño mínimo de fuente de 9 puntos sin superposición de etiquetas y conservando intactos el conteo de filas (`3,481,156`), columnas (`37`), la exclusión temporal documentada de `CLIENTE_ANONIMO` solo en la vista por cliente y el balance contable (`net_sales = $392,170,429.26 USD`).

- [x] **Corrección de salto de línea en cadena literal (09/11/2026):** se corrigió el salto de línea no escapado en `ax.annotate(f'{etiq}\n({pct:.1f}%)', ...)` de la celda 78 y se validó con `ast.parse` la sintaxis de todas las celdas de código del notebook.

---

### Fase 49: Exclusión de `is_employee_sale` de la Tabla de Segmentos (Sección 4.0) (Aplicado por **gera**, 09/11/2026)

- [x] **Simplificación de la sección 4.0 (celdas 31 y 32):** se retiró la fila `'Ventas a empleados (is_employee_sale)'` del diccionario `segmentos` y su comentario en `#### Lectura de los segmentos`, dado que presenta cero valores verdaderos en todo el período 2018–2025 (`0` líneas, `0.00%`).

- [x] **Preservación de la estructura y control contable:** se conservó la columna en `df` para mantener intactas las `37` columnas de la base consolidada (`df.shape == (3_481_156, 37)`) y el balance de ventas netas (`net_sales = $392,170,429.26 USD`).

---

### Fase 50: Complementos de Multicolinealidad (VIF), Control de Variable Confusora y Concentración de Pareto en el EDA (Aplicado por **gera**, 10/11/2026)

- [x] **Diagnóstico de multicolinealidad mediante VIF en la sección 4.3 (celdas 52 y 53):** siguiendo la metodología de `Hospital_LOS_Prediction_CLASE1.ipynb` y `RegresionParte2.pdf` de la carpeta teórica de UTEC, se incorporó el cálculo del Factor de Inflación de la Varianza (VIF) sobre la serie agregada `semanal` (`2,242` observaciones), evidenciando multicolinealidad severa (`VIF > 5.0` en las 7 variables, lideradas por `23,420.1` en ventas netas, `8,895.2` en margen y `2,987.7` en costo) que justifica el uso de rezagos históricos y regularización Ridge en el Bloque 6.

- [x] **Estratificación de devoluciones por rango de importe y canal en la sección 4.6 (celdas 71 y 72):** aplicando el análisis de variables confusoras de `Faltas_medicas.ipynb` (sección 4.5), se desglosó el panel `axes[1, 1]` en barras comparadas (`Procesada en tienda física` frente a `Procesada en canal web`) junto a la curva del total por tramo (`1.1%` a `9.6%`), verificando que la proporción de devoluciones sube con el precio dentro de ambos canales (`0.6%` a `4.6%` en web y `1.7%` a `20.1%` en tienda física).

- [x] **Concentración de Pareto (80/20) en catálogo y marcas en la sección 4.7 (celdas 75 y 76):** siguiendo el criterio de Pareto de `Faltas_medicas.ipynb` (sección 3.4), se documentó el peso acumulado en los subtítulos de los paneles (`99.0%` en las 12 subclases principales, `99.7%` en las 7 clases líderes de joyería y `86.4%` en las 12 marcas principales de margen) y se desplegó la tabla de corte del 80% (`7/27` subclases reúnen el `84.0%` de la venta, `3/37` clases el `80.8%` y `7/210` marcas el `80.6%` del margen), preservando la anonimización (`Marca propia`) y el balance contable.

---

### Fase 51: Reubicación de Construcción de Variables y Partición Temporal al Bloque 5 (Aplicado por **gera**, 10/11/2026)

- [x] **Alineación estructural con el índice general (`Bloque 0.2`) y la referencia de clase (`Faltas_medicas.ipynb`):** sin alterar la posición ni el número total de celdas del notebook (`95` celdas), se actualizaron los encabezados markdown de las celdas `79`, `80`, `82`, `84`, `86` y `90` para que el **Bloque 5 (`Ingeniería de variables`)** agrupe formalmente la construcción de la tabla semanal y las 18 variables de series temporales (`### 5.1 Construcción de la tabla semanal y variables de series temporales`, celdas 80 y 81) junto con la división cronológica (`### 5.2 Partición temporal (80% entrenamiento y 20% prueba)`, celdas 82 y 83).

- [x] **Renumeración del Bloque 6 (`Modelado`) y limpieza de anclas duplicadas:** se eliminó el texto preliminar duplicado que permanecía al final de la celda `79`, se ubicó el inicio del `<a id="bloque-6"></a> ## Bloque 6. Modelado` en la celda `84` (`### 6.1 Regresión lineal base: entrenar y predecir`), y se renumeraron las subsecciones de evaluación comparativa (`### 6.2 Comparar los pronósticos y validación cruzada temporal` en la celda 86) y de proyección anual (`### 6.3 Probar una predicción puntual y proyectar un año completo (52 semanas)` en la celda 90).

---

### Fase 52: MAE en Porcentaje y Ejemplo Enriquecido de la Semana Minorista 6 (Aplicado por **gera**, 10/11/2026)

- [x] **MAE relativo en las tablas de evaluación (celdas 87 y 92):** se agregaron las columnas `MAE (% media)` (MAE dividido por la venta media del período evaluado) y `MAPE (%)` a la evaluación en prueba, a la validación cruzada temporal (`MAE medio (% media)`) y a la proyección anual 2025; la celda 92 se simplificó con la función auxiliar `metricas_anuales`.

- [x] **Resultados en prueba (69 semanas, venta media `$73,686.36`):** `SARX + Fourier` `14.02%` (`MAPE 14.56%`), regresión lineal `14.11%`, boosting `17.42%`, `Holt-Winters` `19.63%` y referencia anual `22.90%`; en validación cruzada `SARX + Fourier` promedia `13.56%`, y en la proyección 2025 alcanza `17.08%` semanal y `9.98%` mensual.

- [x] **Ejemplo de la semana minorista 6 (San Valentín, celda 91):** la simulación (`1.a`) muestra para cada modelo su pronóstico, MAE histórico en USD y en %, y los rangos esperados `±MAE %` y `±MAE USD`; el contraste real (`1.b`) compara los cinco métodos con la semana del `15/02/2025` (venta real `$81,528.80`): regresión lineal `2.50%`, `SARX + Fourier` `10.48%`, referencia anual `21.22%`.

- [x] **Textos actualizados (celdas 90 y 93):** la sección 6.3 describe las nuevas salidas y los bloques 7 y 8 incorporan las métricas porcentuales y la lectura del caso de San Valentín.

- [x] **Incidencia corregida antes del commit:** un borrador del Bloque 7 citaba `17.28%` como MAE medio de la validación cruzada sin haberlo calculado; al ejecutar la celda se obtuvo `13.56%` y se corrigió el texto.

---

### Fase 53: MAE y RMSE Semanales en la Predicción Puntual de la Sección 6.3 (Aplicado por **gera**, 11/11/2026)

- [x] **Tabla `1.a` (celda 91):** cada pronóstico simulado de la semana minorista 6 muestra ahora las métricas semanales del modelo en prueba: `MAE` (USD y % de la venta media), `RMSE` (USD y % de la venta media), `R²` y los rangos `±MAE` y `±RMSE`; por ejemplo, `SARX + Fourier` pronostica `$94,541` con `MAE = $10,333` (`14.02%`) y `RMSE = $13,692` (`18.58%`).

- [x] **Tabla `1.b` (celda 91):** el contraste con la semana real del `15/02/2025` incorpora `MAE` y `RMSE` de prueba de cada modelo e indica si el error de esa semana quedó dentro de `±MAE` (sí para regresión lineal, `SARX + Fourier` y boosting; no para `Holt-Winters` y la referencia anual).

- [x] **Texto de la sección 6.3 (celda 90)** actualizado para describir las nuevas métricas.

---

### Fase 54: Integración de Boxplot de Valores Extremos, Dispersión de Descuentos y Devoluciones de Enero y Tienda en el EDA (Aplicado por **gera**, 11/11/2026)

- [x] **Boxplot de `net_sales` en escala lineal completa (celdas 46 y 47, sección 4.2.1):** se amplió la celda 46 a un panel `1x2` que combina la densidad en escala logarítmica con el boxplot horizontal en escala completa de `df_eda['net_sales']`, mostrando la caja intercuartílica comprimida entre `$25.00` (`p25`) y `$142.80` (`p75`), la mediana global de `$68.00` y los extremos desde `-$13,040.00 USD` hasta `+$55,440.00 USD`.

- [x] **Pico post-navideño de devoluciones en semanas 1 a 5 y tasa por tienda física (celdas 70 y 72, sección 4.6):** se incorporó en la celda 70 un panel `1x2` con la curva semanal de devoluciones (`retail_week` `1 a 52`), destacando el tramo de enero (semanas `1 a 5`: `15.1%` en importe y `9.8%` de las líneas, con pico en la semana 1 de `23.0%` y `13.6%`, frente a `7.7%` y `5.4%` en las semanas `6 a 52`), junto con el desglose de tasa de devolución por tienda física operativa (`>= $1M` de venta bruta: desde `6.5%` en `BOSTON Newbury` hasta `15.2%` en `Williamsburg`) separando compras de tienda y compras originadas en `Web Warehouse` (`11.6%` a `25.8%` del importe devuelto en mostrador).

- [x] **Dispersión de `discount_total` frente a `gross_sales` (celdas 75 y 76, sección 4.7):** se integró en la celda 75 el gráfico de dispersión sobre una muestra aleatoria de `5,000` líneas de venta (`random_state=42`) con guías de pendiente en `10%`, `15%`, `20%`, `30%` y `50%` y la base sin descuento en `$0 USD` (`68.2%` de las líneas), documentando su lectura en la celda 76 sin alterar la estructura de `95` celdas del notebook.

---

### Fase 55: Evaluación Incremental por Grupos de Variables, Verificación de 364 Días, Diagnóstico de Multicolinealidad (VIF) y Escalado Trimestral en los Bloques 5 a 9 (Aplicado por **gera**, 11/11/2026)

- [x] **Grupos explícitos de variables y verificación `364 días` vs. `retail_week` (celdas 80 a 83, Bloque 5):** se estructuraron las variables en cuatro bloques (`G0 Base`, `G1 Calendario`, `G2 Historia y ventanas`, `G3 Armónicos de Fourier`) y se documentó en la celda 83 la tabla comparativa entre definir el año anterior por `retail_week` (`371` días en `2025` tras las `53` semanas de `2024`, `MAE = $19,640.93 USD` / `26.65%`) frente a `52` semanas exactas (`364` días, `shift(52)`, `MAE = $16,873.40 USD` / `22.90%`, mejora de `-14.1%`).

- [x] **Diagnóstico de multicolinealidad (`VIF <= 5`) en entrenamiento (celda 83, sección 5.2):** se calculó el `VIF` sobre las `14` variables de historia y calendario en el conjunto de entrenamiento, identificando y podando iterativamente las tres medias móviles colineales (`media_movil_4s` con `VIF = inf`, `media_movil_12s` con `VIF = 45.0` y `media_movil_8s` con `VIF = 7.3`) para conformar el subconjunto libre de colinealidad `VARIABLES_SIN_VIF_RL` (`11` variables).

- [x] **Trazabilidad incremental de grupos de variables e importancia de predictores (celdas 84 y 85, sección 6.1):** se compararon las `6` etapas de variables (`G0 Base`, `G0+G1 Calendario`, `G0+G2 Historia`, `G0+G1+G2 Completo sin Fourier`, `Reducido sin VIF > 5` y `Series Temp. + Fourier`) en `Regresión lineal (OLS)`, `Regresión Ridge` y `Boosting de árboles`, junto con un panel gráfico `1x2` del `MAE (% media)` por etapa y la importancia de variables en `Boosting` (`venta_semana_anterior` `68.6%`, `media_movil_4s` `14.8%`, `es_previa_navidad` `7.5%`, `venta_hace_52_semanas` `7.1%`).

- [x] **Escalado por horizonte temporal en 2025 y actualización de conclusiones (celdas 90, 92 y 93):** se incorporó en la celda 92 la agregación trimestral (`4 trimestres`, `resample('QE')`) junto a la semanal (`52 semanas`) y mensual (`12 meses`), mostrando cómo el `MAE (% media)` de `SARX + Fourier` desciende de `17.08%` (semanal) a `9.98%` (mensual), `7.85%` (trimestral) y `+0.97%` en el cierre anual de `2025`, y se actualizaron los `Bloques 7, 8 y 9` en la celda 93.

---

### Fase 56: Reestructuración del Modelado Iterativo Paso a Paso siguiendo el Planteamiento de Camilo y la Reunión (Aplicado por **gera**, 12/11/2026)

- [x] **Bloque 5 limpio con únicamente rezagos base (`celdas 80 a 83`):** se eliminó la creación anticipada de las `18` variables al inicio del modelado. La celda 81 construye la serie semanal de `Williamsburg` (`344` semanas continuas entre `12/01/2019` y `27/12/2025`, `275` entrenamiento / `69` prueba) con solo **`2` rezagos elementales** (`venta_semana_anterior` y `venta_hace_52_semanas`), y la celda 83 centraliza los ayudantes compartidos de evaluación y gráficos para comparar exactamente el mismo universo temporal en todas las iteraciones.

- [x] **Ensayo 1 — Modelos Base e identificación visual de errores (`celdas 84 y 85`, sección 6.1):** se entrenaron `Regresión lineal (OLS)` (`MAE = $13,308.92 USD` / `18.06%`, `R² = 0.39`) y `Boosting de árboles` (`$13,896.05 USD` / `18.86%`, `R² = 0.33`) frente a ambas referencias ingenuas (`$16,873.40` anual y `$14,925.77` semana previa), mostrando el panel de `4` métricas (`MAE`, `RMSE`, `R²`, `Sesgo`) y las `5` semanas de mayor desvío (`-$86,861.44` en previa de Navidad y `+$48,068.80` el `04/01/2025`).

- [x] **Ensayo 2 — Incorporación paso a paso del Calendario comercial (`celdas 86 y 87`, sección 6.2):** se crearon directamente en este paso los `6` indicadores conocidos de antemano (`es_black_friday`, `es_previa_navidad`, `es_cierre_navidad`, `es_san_valentin`, `es_dia_madre`, `es_post_evento`) y se reentrenaron todos los modelos, reduciendo el `MAE` lineal un **`20.27%`** hasta `$10,611.67 USD` (`14.40%`, `R² = 0.64`) y el de `Boosting` un `9.07%` (`$12,635.63 USD`), con efecto marginal visible en dólares por evento.

- [x] **Ensayo 3 — Historia extendida de ventas (`celdas 88 y 89`, sección 6.3):** se agregaron `t-2`, medias móviles (`4s`, `8s`, `12s`), `volatilidad_4s` e `impulso_4s_12s` en dos sub-ensayos (`3a Base + Historia sin cal.` con `17.42%` y `3b Base + Cal. + Historia` con `13.86%`), evidenciando los cambios de signo en `OLS` causados por la colinealidad entre ventanas.

- [x] **Ensayo 4 — Multicolinealidad (`VIF`), Modelo Reducido, `Ridge` (+ Fourier) y control de sobreajuste (`celdas 90 y 91`, sección 6.4):** se ejecutó la poda `VIF <= 5` (`11` variables tras descartar `media_movil_4s`, `media_movil_12s` y `media_movil_8s`) y se añadieron los `4` armónicos estacionales de Fourier para evaluar `Regresión Ridge (alpha=15.0)`, alcanzando el menor error en prueba (`MAE = $10,332.94 USD` / `14.02%`, `R² = 0.69`, razón `Prueba/Entreno = 0.90x`). Se excluyó `Holt-Winters` del flujo principal conforme a lo acordado en reunión para priorizar modelos interpretables (`OLS`, `Ridge` y `Boosting`).

- [x] **Verificación `364 días` vs. `retail_week`, `TimeSeriesSplit` y escalamiento por horizontes (`celdas 92 a 98`, secciones 6.5, 6.6 y Bloques 7 a 10):** se demostró el impacto de `364 días` (`-14.1%` en referencia ingenua y `-1.5%` en `OLS`), se validó la estabilidad en `5` pliegues expansivos (`SARX + Fourier Ridge` líder con `MAE medio = $12,379.86 USD` / `13.56%`, `R² medio = 0.36`), se contrastó la semana puntual `6` de `2025` (`San Valentín`: `0.59%` en Lineal y `10.48%` en `SARX+Fourier` dentro de `±MAE`) y se escaló `2025` de `52 semanas` (`17.08%`) a `12 meses` (`9.98%`, `R² = 0.73`), `4 trimestres` (`7.85%`) y `Total anual` (`+2.26%`), conservando `3,481,156` filas y `$392,170,429.26 USD` (`$287,699,163.91 USD` 2022–2026) intactos en el Bloque 10.

---

### Fase 57: Reestructuración Didáctica de las Secciones 5 y 6 con Esquema Antes, Código y Análisis en Cada Paso (Aplicado por **gera**, 17/11/2026)

- [x] **Esquema uniforme `Antes -> Código y gráficos -> Análisis de resultados` en todas las subsecciones (`celdas 80 a 109`):** se reordenaron los **Bloques 5 y 6** conservando intactas las celdas `0` a `79` para que cada etapa presente primero el objetivo y variables del ensayo sin adelantar hallazgos, luego el código ejecutable con tablas y gráficos, y inmediatamente después su lectura crítica con la decisión que enlaza con la etapa siguiente.

- [x] **Separación limpia del Bloque 5 (`5.1` celdas `80–82` y `5.2` celdas `83–86`):** se separó la tabla semanal base (`344` semanas operativas continuas de `Williamsburg`) de la partición cronológica `80/20` (`275` entrenamiento / `69` prueba, venta media `$73,686.36 USD`) y de la definición de funciones auxiliares compartidas (`celda 85`), cerrando cada parte con su propio análisis escrito.

- [x] **Lectura posterior paso a paso en los ensayos `6.1` a `6.5` (`celdas 87 a 101`):** se incorporaron secciones específicas de análisis tras cada ensayo (`6.1 Base`: `MAE OLS = $13,308.92` / `18.06%`; `6.2 +Calendario`: caída de `-20.27%` hasta `$10,611.67` / `14.40%`; `6.3 +Historia`: colinealidad e inversión de signos en `OLS`; `6.4 VIF, Ridge + Fourier y sobreajuste`: `SARX + Fourier Ridge` líder con `$10,332.94` / `14.02%`, `R² = 0.69` y razón `Prueba/Entreno = 0.90x`; `6.5 Verificación 364 días`: mejora de `-14.1%` en referencia anual y `-1.5%` en `OLS`).

- [x] **División de `6.6` (`TimeSeriesSplit`) y `6.7` (Predicción puntual y escalamiento `2025`) más síntesis de Bloques `7–10` (`celdas 102 a 109`):** se separó la validación cruzada de `5` pliegues (`SARX + Fourier Ridge` con `MAE medio = $12,379.86 USD` / `13.56%`) de la aplicación puntual en Semana `6` (`0.59%` en Lineal `Base+Cal.` frente a `21.22%` en referencia anual) y de la proyección anual `2025` escalada por horizonte (`17.08%` semanal $\rightarrow$ `9.98%` mensual $\rightarrow$ `7.85%` trimestral $\rightarrow$ `+2.26%` anual), verificando en `.venv` las `110` celdas totales sin errores ni alteración contable (`3,481,156` filas y `$392,170,429.26 USD`).

---

### Fase 58: Retiro Completo de Ridge, Separación de 6.4a/6.4b y 6.7/6.8, Validación Multi-Ubicación y Actualización del Índice (Aplicado por **gera**, 17/11/2026)

- [x] **Eliminación total de `Ridge` en los Bloques 5 a 10:** se retiró `Regresión Ridge` de las funciones compartidas (`celda 85`), del cuarto ensayo (`celdas 96–101`), de `TimeSeriesSplit` (`celda 106`) y de la proyección anual `2025` (`celda 113`), demostrando que podar la colinealidad por `VIF <= 5` deja lista la `Regresión lineal (OLS)` sin penalización adicional (`OLS Reducido + Fourier`: `MAE = $10,488.87 USD` / `14.23%`, `R² = 0.66`).

- [x] **Subsecciones desdobladas (`6.4a`, `6.4b`, `6.7` y `6.8`):** se separó `6.4` en **`6.4a` (`VIF` y `Modelo Reducido`, celdas `96–98`)** y **`6.4b` (`Fourier`, trazabilidad global y control de sobreajuste, celdas `99–101`)**, y se desdobló la antigua celda `106` en **`6.7` (`Predicción semanal puntual` con detección calendario exacta por fecha objetivo `FECHA_OBJETIVO_SIMULADA`, celdas `109–111`)** y **`6.8` (`Escalamiento por horizontes 2025` con `OLS + Fourier`, celdas `112–114`)**.

- [x] **Panel visual de `4` métricas y validación multi-ubicación (`celdas 105 a 108`):** se reutilizó `graficar_panel_4_metricas` sobre la comparativa final de prueba (`celda 106`) y se añadió la evaluación cruzada por sucursal operativa (`>= 100` semanas continuas tras `t-52`, `celda 107`), confirmando que el enfoque supera a la referencia anual en las cuatro sedes maduras (`Web Warehouse` `18.5%` vs. `21.3%` con `R² = 0.85`, `Williamsburg` `14.2%` vs. `22.9%`, `SOHO` `15.3%` vs. `18.8%` y `Wedding Annex` `45.5%` vs. `61.7%`).

- [x] **Mejora de resultados en uso puntual y anual `2025` sin `Ridge` (`celdas 110 a 116`):** en San Valentín `2025`, `OLS Reducido + Fourier` redujo su desvío puntual a **`1.80%`** (`-$1,467.30 USD`), y en la proyección ciega de `2025` bajó el error a **`17.21%`** semanal (`R² = 0.61`), **`9.75%`** mensual (`R² = 0.75`), **`7.46%`** trimestral (`R² = 0.72`) y **`+0.60%`** anual (`$3,701,829.27` vs. `$3,679,704.43 USD`).

- [x] **Coherencia documental y verificación final:** se actualizó la tabla de estados del índice en la `celda 0` (`Bloques 7 a 9` marcados como `Desarrollado`), se añadió salida explícita en `celda 85` y referencia explícita a `Williamsburg` en cada análisis, ejecutando las `117` celdas en `.venv` sin errores y conservando `3,481,156` filas y `$392,170,429.26 USD`.

---

### Fase 60: Resumen del notebook en Google Slides (gera, 18/11/2026)

Se actualizó la [presentación existente](https://docs.google.com/presentation/d/1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo/edit) para exponer los bloques 0 a 10 en 17 diapositivas con notas de 15 minutos en total.

Se contrastaron los objetivos, el EDA, la preparación semanal, los ensayos OLS y boosting, el análisis de errores, los cuatro locales y las aplicaciones semanal y anual con el código y las salidas guardadas.

La versión anterior citaba 2022–2025 y LightGBM como trabajo pendiente; se sustituyeron por el período 2018–2025 y los resultados del estimador realmente utilizado, GradientBoostingRegressor de scikit-learn.

Un recálculo independiente del CSV en Python 3.11 de `.venv` confirmó 3.148.642 líneas y USD 346.748.552,11 en la vista de estudio, USD 392.170.429,26 en el consolidado ampliado y el control histórico de USD 287.699.163,91 en su tramo original.

Se verificaron el texto, el orden y los tiempos de las notas en la presentación guardada; se conservaron las láminas sobre Git, hipótesis y habilidad EDA.

El notebook y sus datos no se modificaron ni se volvieron a entrenar los modelos para esta tarea documental.

Próximo paso: ensayar la exposición con las notas y contrastar las especificaciones elegidas en una ventana temporal nueva.

---

### Fase 61: Incorporación de Subsección Previa sobre Origen, Extracción y Preparación del Dataset en Bloque 0 (Aplicado por **gera**, 19/11/2026)

- [x] **Subsección `Origen, extracción y preparación del dataset` en la celda `2` (entre `0.1` y `0.2` de [`sales-revenue-jewery.ipynb`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/sales-revenue-jewery.ipynb#L36-L50)):** se redactó y corrigió el resumen ejecutivo de extracción en BigQuery (`2/01/2018` al `30/09/2026`, `3,512,042` líneas y `40` columnas sin duplicados de `line_id`), anonimización de ubicación/marca, validación del contrato de carga, exclusiones contables (`30,622` líneas con `rpt_ignored == True` y `264` anulaciones `Reversal`/`Reversed`), tratamiento de nulos, descarte de tres columnas vacías (`item_season`, `promo_name` y `promo_amt`) y balance contable final (`3,481,156` líneas, `37` columnas y `$392,170,429.26 USD`).

- [x] **Sincronización y verificación:** se limpiaron los saltos iniciales residuales de la celda `2` tanto en el buffer abierto del editor como en disco (`120` celdas totales, sintaxis `AST` verificada); no se modificó código ni se requirió reejecución del modelo.

---

### Fase 62: Revisión y Mejora de Textos y Consistencia en Bloques 0, 1 y 3 (Aplicado por **gera**, 19/11/2026)

- [x] **Bloque 0 — Presentación (celdas `2` y `3`):**
  - Se corrigió la numeración duplicada de `### 0.2` y la jerarquía de `Etapa 2` (`####`), ordenando el bloque de `0.1` a `0.4`.

  - En `0.1` y `0.2`, se precisó el alcance completo actual (incluyendo generalización multi-ubicación en `6.6` y horizontes agregados en `6.8`) y el período superpuesto entre extracciones (`1 de enero de 2023 al 31 de agosto de 2026`).

  - En `0.3` (`Alcance e índice`), se actualizó el resumen general y la fila 10 para enlazar a `10. Control de cierre` (`Desarrollado`) en lugar de `Próximos pasos`; en `0.4` (`Entorno de trabajo`), se retiró la referencia obsoleta a `scipy` para suavizamiento exponencial.

- [x] **Bloque 1 — Carga de datos (celdas `5` y `7`):**
  - Se documentó la anonimización por confidencialidad ejecutada antes de `df.head()`, la falta de orden cronológico en `df.tail()` (muestra diciembre de 2023 aunque el rango validado alcanza septiembre de 2026), la confirmación de dimensiones iniciales (`3,512,042 x 40`) y se corrigió la tilde en el comentario `# Mostrar las últimas filas`.

- [x] **Bloque 3 — Limpieza (celdas `15`, `16`, `18`, `21`, `22`, `23`, `25` y `30`):**
  - En `3.1` y celda `16`, se aclaró la permanencia de las `59` líneas válidas de `Deposit` (`rpt_ignored == False`), la diferencia entre `txn_type == 'Return'` (`101,851`) e `is_return == True` (`206,480` por tickets `Mixed`) y la verificación del balance contable al cierre de `3.4`.

  - En `3.2` y `3.2.1`, se incorporaron `206,480` devoluciones totales, `43,384` sin rezago informado (`21.01%`), `13,547` ceros explícitos, `Percentil 90` (`239` $\rightarrow$ `90` días) e interpretación de la caída del `62.4%` en la media.

  - En `3.3`, se clasificaron las `14` columnas con nulos en tres categorías y se añadieron `item_season`, `promo_name` y `promo_amt` al diccionario `clasificacion_negocio` de la celda `23`, eliminando los `NaN` de la tabla desplegada.

  - En `3.4` y `3.5`, se resumió la evidencia de nulos condicionales (`94.69%` vs. `0.95%` en `ship_to_postal`; `100.00%` vs. `2.07%` en `return_reason`), se explicitaron todas las etiquetas aplicadas y el signo negativo de `markdown`, y se cerró con `0` filas eliminadas, `0` nulos no estructurales y `$0.00` de variación sobre `$392,170,429.26 USD`.

- [x] **Verificación y control contable:** se ejecutó el notebook completo (`120` celdas en `.venv`, kernel `sales-revenue-env`) con `0` errores, conservando intactos la estructura de celdas, `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** evaluar la limpieza de importaciones en desuso de la celda `4` (`minimize`, `Ridge`, `make_pipeline`, `StandardScaler`, `Markdown`) si se busca simplificar aún más el arranque del notebook.

---

### Fase 63: Auditoría de Tickets `Mixed`, Signos Contables e Invariantes en Bloque 3 (Paso A) (Aplicado por **gera**, 19/11/2026)

- [x] **Separación explícita de tickets `Mixed` con rezago heredado (`3.3`, `3.4` y `3.5`):**
  - Se actualizó la clasificación de negocio en `781dfe0a` y la lectura en `b4c6d669`, `17acda30` y `9e505ba6` para distinguir dentro de los `245,097` valores informados de `return_lag_days` las `163,096` devoluciones (`is_return == True`) de las **`82,001` líneas de venta por cambio en tickets `Mixed`** (`is_return == False`), corrigiendo la descripción previa de `3.5` sin alterar filas ni imputaciones.

- [x] **Aserciones de invariantes de rango y consistencia temporal (`e1b6d29c`):**
  - Se incorporó `validar_invariantes_limpieza(datos)` junto a `validar_nulos` comprobando `return_lag_days >= 0`, `markdown <= 0.0`, `hour` en `[0, 23]` y coincidencia `100%` de `date_key` con `date`, sin modificar el DataFrame `df`.

- [x] **Tabla de auditoría cuantitativa sin exclusión de filas (`e1b6d29c`):**
  - Se cuantificaron `82,001` ventas `Mixed` con `return_lag_days` informado, `780` ventas (`~is_return`) con `net_sales < 0`, `9` devoluciones (`is_return`) con `net_sales > 0`, `159` líneas con `qty` fraccionaria (`±0.5` en `Jewelry`), `18,244` líneas con `discount_total < 0`, `63,868` líneas con `|margin - (net_sales - cogs)| > $0.01`, `284,279` ventas con `cogs == 0` y `0` filas verdaderas en `is_employee_sale`.

- [x] **Verificación y control contable:** ejecución completa del notebook (`121` celdas en `.venv`, kernel `sales-revenue-env`) con `0` errores, conservando intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD` (`Delta: $0.00`).

**Próximos pasos:** evaluar el **Paso B** del plan de limpieza (parseo único de `date`, decisión sobre `is_employee_sale` y centralización de `ship_to_postal`, `return_reason` y banderas de calidad de margen/2022).

---

### Fase 64: Corrección de Textos y Consistencia Numérica en Bloques 4, 5 y 6 (Aplicado por **gera**, 19/11/2026)

- [x] **Bloque 4 — Análisis exploratorio:**
  - En `4.0` (`eda_vistas_md`), se incorporaron las proporciones exactas excluidas de `2026` (`9.55%` de las líneas y `11.58%` de `net_sales`).

  - En `4.2.1` (`eda_univariado_sintesis`), se corrigió el percentil 75 de `return_lag_days` original (`41` días en lugar de `42`).

  - En `4.3` (`eda_correlacion_sintesis`), se retiró la mención obsoleta a la regularización `Ridge` en el Bloque 6 (sustituida por poda `VIF <= 5` en `OLS`) y se añadió la línea en blanco faltante antes de `### 4.4 Evolución temporal y estacionalidad`.

  - En `4.4` (`eda_temporal_sintesis`), se actualizó el rango anual de participación de las cinco semanas pico (`20.8%` en 2018 a `29.4%` en 2020, en lugar de `22.7%` a `28.1%`).

  - En `4.5` (`eda_canal_sintesis`), se ajustó la comparación de ticket promedio de `Wedding Annex` frente al resto de tiendas físicas (`$1,330.3` frente a `$199.6`).

  - En `4.7` (`eda_producto_sintesis`), se corrigieron los precios netos por unidad y márgenes por departamento del período `2018–2025` (`Jewelry`: `$151.7` y `63.8%`; `Home & Gifts`: `$14.9` y `49.9%`; `Beauty`: `$18.5` y `52.3%`).

- [x] **Bloques 5 y 6 — Ingeniería de variables base y modelado iterativo:**
  - Se eliminaron saltos iniciales residuales en `5f7b55ca` (`5.1`) y `17ec73a9` (`6.1`) y se dividió la oración extensa de agregación semanal en `5.1` respetando el espaciado Markdown.

  - En `1966be3a` (`5.1`), se precisaron las `20` semanas descontadas tras `t-52` por el cierre de `2020` y su ventana de continuidad (`416 - 52 - 20 = 344` semanas).

  - En `c71ca552` (`6.3`), `f714fa72` (`6.6`) y `0c32c0c8` (`6.7`), se reemplazó `"modelos complejos"` por `"penalizaciones adicionales"`, se corrigió el umbral de sucursales recientes (`< 100` semanas en lugar de `< 80`) y se homogeneizó el formato de porcentaje/moneda de `OLS Reducido + Fourier`.

- [x] **Verificación y control contable:** ejecución íntegra de las `121` celdas en `.venv` (`sales-revenue-env`) con `0` errores, manteniendo intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** mantener sincronizadas las métricas narrativas con las salidas del notebook y evaluar si se ejecuta el **Paso B** del plan de limpieza en una fase posterior.

---

### Fase 65: Reorganización del Bloque 4 Orientado a Modelos y Creación de Guía de Ayuda para Sección 6 (Aplicado por **gera**, 19/11/2026)

- [x] **Reestructuración del Bloque 4 en dos partes (`4.0`–`4.5` y `4.6`–`4.8`):**
  - **Parte I — EDA orientado al modelado (`4.0`–`4.5`):** se centró el análisis en la unidad semanal cerrada (`W-SAT`) y se retiraron los paneles redundantes (`4.1.2` de hipótesis repetidas, las `10` distribuciones por línea de ticket, las `8` matrices de correlación de importes contemporáneos, el gráfico por hora `hour`, ventas por estado y tabla de `Wedding Annex` en `4.5`).

  - **Nuevas vistas agregadas al servicio de `OLS`, `GradientBoostingRegressor` y Series Temporales:**
    - **`4.2` Madurez de ubicaciones (`eda_canal_aperturas`):** gráfico visual de ventas acumuladas y meses observados frente al umbral `>= 100` semanas tras `t-52`.

    - **`4.3` Univariado del objetivo semanal (`eda_obj_univariado_code`):** `boxplot` + histograma alineados con media y mediana (`Williamsburg`: media `$78,793`, mediana `$79,906`, asimetría `0.48`; `Empresa`: media `$831,096`, mediana `$723,512`, asimetría `2.54`).

    - **`4.4` Dinámica temporal multi-horizonte (`eda_temporal_quarter_ive`):** **`IVE` por Quarter (`Q1–Q4`, suma `= 4.000`: `Q4 = 1.461` vs. `Q1 = 0.776` empresa; `1.215` vs. `0.851` `Williamsburg`)**, serie original vs. desestacionalizada, dispersión anual y caída del `CV %` desestacionalizado al agregar horizontes (`28.76%` semanal $\rightarrow$ `27.62%` mensual $\rightarrow$ `25.47%` *quarter* $\rightarrow$ `23.13%` anual), conservando `ly_date_key`, descomposición ($F_T = 0.664$, $F_S = 0.721$) y `ACF`/`PACF`.

    - **`4.5` Bivariado `X -> y` (`eda_bivariado_code`):** *lag plots* (`t-1` con `r = 0.773` y `t-52` con `r = 0.337`) coloreados por campaña comercial, `barplot` por tipo de semana (`Previa Navidad = $161,205` vs. `Semana normal = $74,914`) y `Quarter`, y correlación con los antecedentes reales.

  - **Parte II — Contexto comercial y negocio (`4.6`–`4.8`):** se conservaron íntegras las secciones de devoluciones, productos/Pareto/descuentos y clientes/mapas geográficos, asegurando `TIENDAS_FISICAS` y `tickets_venta` desde `4.0`.

- [x] **Documento resumen y guía para el entrenamiento en Sección 6:** se creó [`guia_eda_y_modelado_bloque6.md`](guia_eda_y_modelado_bloque6.md) detallando la tabla comparativa Antes vs. Después y cómo cada pieza del EDA orienta la especificación, poda `VIF`, límites de extrapolación en `Boosting`, `364` días y escalamiento `Semanal -> Mensual -> Quarter -> Anual`.

- [x] **Verificación y control contable:** se actualizó el índice del Bloque `0.3` y se ejecutaron las `107` celdas totales del notebook en `.venv` (`sales-revenue-env`) con `0` errores, manteniendo intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** mantener sincronizadas las métricas del EDA con futuras iteraciones de la Sección 6 y consultar `process/guia_eda_y_modelado_bloque6.md` al probar nuevas ubicaciones o transformaciones.

---

### Fase 66: Desacoplamiento de Parte I del EDA respecto de Ubicación Específica (Aplicado por **gera**, 19/11/2026)

- [x] **Refactorización agnóstica de ubicación en Bloque 4 Parte I (`4.0`–`4.5`):**
  - **`4.0` Base de análisis (`eda_vistas_code`):** se reemplazó la serie específica `semanal_eda_wbg` por series generales del negocio (`semanal_eda_empresa`, `semanal_eda_fisicas` para el agregado de tiendas físicas y `panel_semanal_eda` con `2,226` observaciones ubicación-semana operativas en `2018–2025`), dejando `UBICACION_RL` exclusivamente como ejemplo configurable desde el Bloque 5.

  - **`4.2` Madurez de ubicaciones (`eda_canal_aperturas` y `eda_madurez_sintesis`):** ranking y meses observados de las `13` sedes operativas con registro `2018–2025` frente al umbral `>= 100` semanas continuas (`Web Warehouse`, `Williamsburg`, `Wedding Annex` y `SOHO`), sin privilegiar una sucursal particular en la narrativa.

  - **`4.3` Univariado del objetivo (`eda_obj_univariado_code` y `eda_obj_univariado_sintesis`):** `boxplot` + histograma sobre `Total empresa` (`media = $831,096 USD`, `mediana = $723,512 USD`, `asimetría = 2.54`) y `Tiendas físicas agregadas` (`media = $252,273 USD`, `mediana = $215,844 USD`, `asimetría = 0.88`), más tabla resumen incluyendo `Web Warehouse` (`media = $569,387 USD`, `mediana = $470,120 USD`, `asimetría = 3.10`) y el `Panel ubicación-semana` (`media = $153,440 USD`, `mediana = $61,084 USD`, `asimetría = 5.39`).

  - **`4.4` Dinámica temporal multi-horizonte (`eda_temporal_quarter_ive` y `eda_temporal_sintesis`):** cálculo del `IVE` trimestral por canal (`Q4` empresa `1.461` frente a `Q1` `0.776`; `Web Warehouse` `Q4 = 1.587` frente a `0.745`; `Tiendas físicas` `Q4 = 1.225` frente a `0.896`), dispersión anual creciente del total empresa y `CV (%)` desestacionalizado `2021–2025` por horizonte (`23.39%` semanal $\rightarrow$ `23.37%` mensual $\rightarrow$ `21.52%` *quarter* $\rightarrow$ `23.06%` anual dominado por el crecimiento de escala `$38.1M` $\rightarrow$ `$72.5M`).

  - **`4.5` Bivariado `X -> y` (`eda_bivariado_code` y `eda_bivariado_sintesis`):** *lag plots* (`t-1` y `t-52`) y comparación por evento y `Quarter` sobre las `364` semanas del total empresa (`2019–2025`, con `Previa Navidad = $2,610,251 USD` y `Black Friday = $1,993,580 USD` frente a `Semana normal = $787,280 USD`), acompañados de la tabla comparativa entre `Empresa` (`t-1` `r = 0.814`, `t-52` `r = 0.932`) y `Mediana sedes maduras` (`t-1` `r = 0.767`, `t-52` `r = 0.332`).

- [x] **Sincronización de documentación y verificación contable:**
  - Se actualizó [`guia_eda_y_modelado_bloque6.md`](guia_eda_y_modelado_bloque6.md) para reflejar el EDA generalizado y separar claramente el diagnóstico del negocio de su instancia aplicada sobre `UBICACION_RL` en la Sección 6.

  - Ejecución íntegra del notebook (`107` celdas) en `.venv` (`sales-revenue-env`) sin errores y con verificación visual de los cuatro gráficos modificados, manteniendo intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** mantener sincronizadas las métricas narrativas con futuras iteraciones de la Sección 6 al cambiar la ubicación objetivo o incorporar variables de tendencia.

---

### Fase 67: Reordenamiento del EDA (`Negocio` $\rightarrow$ `Previo al Modelado`) y Eliminación de Datos del Modelo en Bloque 4 (Aplicado por **gera**, 20/11/2026)

- [x] **Reordenamiento cronológico y narrativo del Bloque 4 (`sales-revenue-jewery.ipynb`):**
  - **`4.0` Base común (`eda_vistas_md`, `eda_vistas_code`, `eda_vistas_sintesis`):** se ubicó el encabezado `Bloque 4. Análisis exploratorio` al inicio y se dejó `4.0` como infraestructura analítica compartida (`2018–2025`, `tickets_venta`, `devoluciones_fin` y series semanales `W-SAT`).

  - **Parte I — Comprensión del negocio y operación comercial (`4.1`–`4.4`):** se trasladó primero el diagnóstico comercial del negocio en orden lógico: `4.1` Huella comercial, canales y madurez de ubicaciones, `4.2` Productos, descuentos y rentabilidad (definiendo `es_joyeria` explícitamente en `eda_producto_graficos` para independencia de ejecución), `4.3` Comportamiento de las devoluciones y `4.4` Clientes y geografía de envíos.

  - **Parte II — Diagnóstico estadístico y temporal previo al modelado (`4.5`–`4.8`):** a continuación se ordenó la caracterización técnica para modelado: `4.5` Consistencia contable y calendario minorista `4-5-4`, `4.6` Distribución univariada de la venta neta semanal, `4.7` Dinámica temporal multi-horizonte (`Semana`, `Mes`, `Quarter`, `Año` y `ACF`/`PACF`) y `4.8` Relación bivariada entre antecedentes temporales, calendario y venta semanal.

- [x] **Eliminación de fugas del modelado dentro del Bloque 4:**
  - Se limpiaron todas las menciones a subsecciones (`6.1`–`6.8`), métricas de error (`MAE`, `R²`), hiperparámetros (`max_depth=2`) y nombres de algoritmos evaluados posteriormente (`OLS`, `GradientBoostingRegressor`, `VIF`), y se renombró `"Recta OLS"` a `"Tendencia lineal"` en los diagramas de dispersión de `4.8`.

- [x] **Sincronización documental y verificación contable:**
  - Se actualizó el índice `0.3` del notebook y [`guia_eda_y_modelado_bloque6.md`](guia_eda_y_modelado_bloque6.md) al nuevo orden (`4.0` base, Parte I `4.1`–`4.4` Negocio, Parte II `4.5`–`4.8` Diagnóstico previo al modelado).

  - Ejecución íntegra de las `110` celdas del notebook en `.venv` (`sales-revenue-env`) con `0` errores, manteniendo intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** consultar la Parte II (`4.5`–`4.8`) como fundamento empírico antes de avanzar a los Bloques 5 y 6, manteniendo la separación cronológica entre exploración y resultados del modelado.

---

### Fase 68: Paleta Cromática Consistente por Año (`COLORES_ANIO`) en Sección `4.7` (Aplicado por **gera**, 20/11/2026)

- [x] **Unificación visual aislada por año en `4.7` (`sales-revenue-jewery.ipynb`):**
  - **`eda_temporal_serie`:** se definió el diccionario único **`COLORES_ANIO`** (`2018`: `#64748B`, `2019`: `#8B5A2B`, `2020`: `#DC2626`, `2021`: `#059669`, `2022`: `#7C3AED`, `2023`: `#D97706`, `2024`: `#0284C7`, `2025`: `#1E3A8A`) reemplazando `tonos`, y se pasó la línea punteada `Reparto uniforme (8.3%)` a gris carbón (`#334155`) para evitar cruces con `2023`.

  - **`eda_temporal_semanas`:** se reemplazó `tonos_semana` por `COLORES_ANIO` manteniendo trazo destacado para `2025` (`2.3` frente a `1.6`) y sombreado neutro en el cuarto trimestre minorista (`COLOR_NEUTRO_CLARO`).

  - **`eda_temporal_interanual`:** se aplicó `COLORES_ANIO` a las barras anuales de `Evolución interanual de las ventas netas (2018-2025)` para enlazar visualmente cada año en las tres gráficas comparativas sin afectar el resto de las figuras del notebook.

- [x] **Verificación y control contable:**
  - Ejecución íntegra de las `110` celdas en `.venv` (`sales-revenue-env`) con `0` errores, inspección visual de los gráficos actualizados e integridad intacta (`3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`).

**Próximos pasos:** consultar la Parte II (`4.5`–`4.8`) como fundamento empírico antes de avanzar a los Bloques 5 y 6, manteniendo la separación cronológica entre exploración y resultados del modelado.

---

### Fase 69: Centralización de `COLORES_ANIO` y Documentación en Bloque 0 (Aplicado por **gera**, 20/11/2026)

- [x] **Promoción de `COLORES_ANIO` al Bloque 0 (`sales-revenue-jewery.ipynb`):**
  - **`0.4` Entorno de trabajo (`75b1fe7e` y `b97d8434`):** se movió la definición de **`COLORES_ANIO` (`2018–2025`)** junto a `ETIQUETAS_VARIABLES` al inicio del notebook, añadiendo una nota en el Markdown de `0.4` y comentarios en el código para explicar al lector que reserva colores fijos para comparaciones entre años mientras las demás gráficas conservan sus paletas por categoría, canal, métrica o modelo.

  - **Eliminación de duplicados (`eda_temporal_serie`):** se retiró el bloque de definición local en `4.7`, manteniendo una única fuente global reutilizable en cualquier gráfico comparativo anual futuro.

- [x] **Verificación y control contable:**
  - Ejecución íntegra de las `110` celdas en `.venv` (`sales-revenue-env`) con `0` errores, manteniendo intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** reutilizar `COLORES_ANIO` en cualquier nueva visualización comparativa anual sin alterar las paletas semánticas de los modelos ni de las métricas.

---

### Fase 70: Estandarización de Bloques 5, 6 y 4 (`Venta real` vs. `Pronosticado` y Secuencia `Tabla/Gráfico` $\rightarrow$ `Explicación` $\rightarrow$ `Resumen`) (Aplicado por **gera**, 20/11/2026)

- [x] **Reestructuración comparativa de los Bloques 5 y 6 (y síntesis de Bloques 7–9):**
  - **Comparación anclada en la `Venta real`:** todas las tablas de métricas (`5.1`, `5.2` y `6.1` a `6.8`) y cuadros resumen colocan siempre en primer lugar la **`Venta real media (USD)`** (`$73,686.36 USD/semana` en las `69` semanas de prueba, `$81,528.80 USD` en San Valentín `2025` y `$3,679,704.43 USD` en el acumulado anual `2025`), seguida inmediatamente por el **`Pronóstico medio (USD)`** (o `Pronosticado`), `Sesgo / Diferencia (USD)`, `MAE (USD)`, `MAE (% media)`, `RMSE (USD)`, `R²` y `Prueba / Entreno`.

  - **Claridad por sección y etiquetas en español:** se añadió una ficha inicial en cada sección (`Objetivo`, `Variables activas`, `Pregunta a responder`), se mapearon las variables técnicas a etiquetas legibles en español (`ETIQUETAS_MODELADO_ES`), se eliminaron los paneles de 4 barras que duplicaban tablas (`6.1` y `6.6`), se incorporaron los rangos de fechas reales en el gráfico de `TimeSeriesSplit` (`6.6`) y se incluyeron las tres barras (`Venta real 2025`, `OLS Base + Calendario` y `OLS + Fourier`) en el gráfico mensual de `6.8`.

- [x] **Secuencia estricta `Gráfico o tabla` $\rightarrow$ `Texto explicativo` $\rightarrow$ `Resumen` en Bloques 5, 6 y 4:**
  - En los **Bloques 5 y 6 (`5.1`–`6.8`)** y en el **Bloque 4 (`4.0`–`4.8`)**, se separaron todas las celdas que producían múltiples salidas visuales para que cada celda de código genere como máximo **`1 Tabla` o `1 Gráfico`**, seguida de inmediato por su celda Markdown de explicación y cerrando cada sección con un resumen.

- [x] **Verificación y control contable:**
  - Ejecución completa de las `171` celdas en `.venv` (`sales-revenue-env`) con `0` errores, `0` celdas con salidas visuales múltiples y `0` celdas visuales consecutivas sin explicación intermedia, manteniendo intactos `3,481,156` filas, `37` columnas y `net_sales = $392,170,429.26 USD`.

**Próximos pasos:** mantener la estructura `Gráfico o tabla` $\rightarrow$ `Texto explicativo` $\rightarrow$ `Resumen` y el orden `Venta real` $\rightarrow$ `Pronosticado` en cualquier ensayo futuro.

---

### Fase 71: Generación en PDF de la Guía de Defensa del Modelo y Explicación de Coeficientes (Aplicado por **gera**, 24/11/2026)

- [x] **Elaboración de documento PDF de defensa ([`guia_defensa_modelo_y_coeficientes.pdf`](guia_defensa_modelo_y_coeficientes.pdf)):**
  - **Recorrido completo de pruebas (`6.1` a `6.8`):** síntesis ejecutiva de 2 minutos, diagrama de flujo experimental y tabla maestra comparando siempre la **`Venta real media ($73,686.36 USD)`** frente al pronóstico medio, sesgo, `MAE`, `R²` y ratio `Prueba / Entreno` desde los modelos base hasta `OLS Reducido + Fourier`, junto con las verificaciones de `364` días (`6.5`), `TimeSeriesSplit` y `4` sedes maduras (`6.6`), caso puntual San Valentín (`6.7`) y presupuesto `2025` multi-horizonte (`6.8`).

  - **Explicación integral de coeficientes y preguntas de tribunal:** cuadro comparativo de todos los interceptos y coeficientes `OLS` (`Ensayos 1, 2, 3b, 4a y 4b`), explicación matemática de la inversión de signos por colinealidad y su corrección mediante `VIF <= 5`, lectura condicional de los eventos negativos en el modelo semanal frente al modelo anual sin `t-1`, comparación técnica frente a `GradientBoostingRegressor` y respuestas breves para defensa oral.

**Próximos pasos:** utilizar `process/guia_defensa_modelo_y_coeficientes.pdf` como soporte para la defensa oral y ajustar eventuales láminas de presentación según el tiempo disponible.

---

### Fase 72: Incorporación del Diccionario Técnico Completo para Defensa en Guía PDF (Aplicado por **gera**, 24/11/2026)

- [x] **Ampliación de [`guia_defensa_modelo_y_coeficientes.pdf`](guia_defensa_modelo_y_coeficientes.pdf) con diccionario integral de defensa:**
  - **Modelos y conceptos de ecuación (`5.1`):** definiciones directas y aplicación en el proyecto de `OLS` (*Ordinary Least Squares*), `GradientBoostingRegressor`, modelos ingenuos (*naive baselines*), intercepto ($\beta_0$), principio *ceteris paribus* y variables binarias (*dummies*).

  - **Métricas de error, ajuste y validación (`5.2`):** fórmulas intuitivas y lectura exacta sobre resultados del proyecto para `MAE` (`USD`), `MAE (% media)` (*WMAPE*), `RMSE`, `MAPE (%)`, `R²`, sesgo medio (*bias*), ratio `Prueba / Entreno` (*overfitting*), *data leakage* y `TimeSeriesSplit`.

  - **Diagnóstico estadístico y series temporales (`5.3`):** definiciones aplicadas de multicolinealidad y `VIF`, rezagos (`t-1`, `t-2`, `t-52`) y reversión a la media, calendario minorista `4-5-4` (`364` frente a `371` días), `IVE`, heterocedasticidad, `CV (%)`, `ACF`/`PACF` y armónicos de Fourier.

**Próximos pasos:** utilizar `process/guia_defensa_modelo_y_coeficientes.pdf` como referencia integral de métricas, pruebas y coeficientes durante la defensa oral.

---

### Fase 73: Incorporación de la Síntesis del EDA y Tablas de Mejores Resultados en Guía PDF de Defensa (Aplicado por **gera**, 25/11/2026)

- [x] **Incorporación del Análisis Exploratorio de Datos (`Bloque 4: 2018–2025`) en [`guia_defensa_modelo_y_coeficientes.pdf`](guia_defensa_modelo_y_coeficientes.pdf):**
  - **Parte I — Comprensión comercial del negocio (`4.1` a `4.4`):** tarjetas ejecutivas con las cifras verificadas de canales y madurez operativa (`$237.55M USD` en `Web Warehouse`, `4` de `13` sedes con `>= 100` semanas tras `t-52`), concentración de Pareto `80/20` y descuentos (`Jewelry` `$151.7 USD/u.`, margen `63.8%`, `68.2%` sin descuento), devoluciones omnicanal (`42.6%` de devoluciones web recibidas en tienda física y salto a `15.1%` en enero) y recurrencia de clientes (`38.6%` recurrentes generan el `71.4%` del ingreso).

  - **Parte II — Puente entre diagnóstico estadístico (`4.5` a `4.8`) y decisiones de modelado:** tabla trazable que vincula cada hallazgo del EDA (`53` semanas minoristas de `2024`, asimetría positiva `2.54`–`5.39`, `IVE Q4 = 1.461`, reducción del `CV (%)` a `21.52%` en *quarter*, `PACF` en `t-1 = 0.823` y `t-52 = 0.320`, y caída de correlación de `t-52` de `0.932` en empresa a `0.332` en sedes maduras) con las decisiones adoptadas en los Bloques 5 y 6 (`shift(52)` a `364` días, `MAE` como métrica rectora, `6` dummies comerciales, poda `VIF <= 5` y armónicos de Fourier).

- [x] **Tablas consolidadas de los mejores resultados por dimensión evaluada (`Venta real` $\rightarrow$ `Pronosticado`):**
  - **Por familia de modelo (`4.1`):** comparativa directa en las `69` semanas de prueba (`Venta real media = $73,686.36 USD`) entre `OLS Reducido + Fourier` (`$74,361.04 USD`, `MAE = 14.23%`, `R² = 0.66`), `OLS Base + Calendario` (`$74,557.95 USD`, `14.40%`), `GradientBoostingRegressor` (`$77,188.21 USD`, `17.15%`) y `Referencia semana anterior` (`$72,432.14 USD`, `20.26%`).

  - **Por esquema de validación y por horizonte temporal en `2025` (`4.2`):** consolidación de los modelos ganadores en prueba fija `80/20` (`14.23%`), `TimeSeriesSplit` de `5` pliegues (`$90,765.44 USD` real frente a `$89,745.12 USD` pronosticado, `MAE = 13.92%`), semana puntual de San Valentín (`$81,528.80 USD` frente a `$82,009.93 USD`, `0.59%`) y proyección `2025` semanal (`17.21%`), mensual (`9.75%`, `R² = 0.75`), trimestral (`7.46%`, `R² = 0.72`) y anual (`$3,679,704.43 USD` frente a `$3,673,815.65 USD`, `-0.16%`, y `$3,701,829.27 USD`, `+0.60%` en `OLS + Fourier`).

  - **Por ubicación operativa madura (`4.3`):** resultados ganadores en `Web Warehouse` (`OLS Base + Calendario`, `18.47%` vs. `21.32%`, `R² Fourier = 0.85`), `SOHO` (`Boosting de árboles`, `14.21%` vs. `18.80%`), `Williamsburg` (`OLS Reducido + Fourier`, `14.23%` vs. `22.90%`) y `Wedding Annex` (`OLS Reducido + Fourier`, `45.48%` vs. `61.69%`).

**Próximos pasos:** emplear la guía actualizada de extremo a extremo (`EDA` $\rightarrow$ `Modelado` $\rightarrow$ `Mejores Resultados` $\rightarrow$ `Coeficientes` $\rightarrow$ `Diccionario`) para la defensa oral del proyecto.

---

### Fase 74: Incorporación del Análisis en Profundidad de `6.3`, `6.4`, Multicolinealidad y Elección de `VIF` en Guía PDF (Aplicado por **gera**, 25/11/2026)

- [x] **Ampliación de la Sección 3 (`Subsección 3.1`) en [`guia_defensa_modelo_y_coeficientes.pdf`](guia_defensa_modelo_y_coeficientes.pdf):**
  - **Distinción conceptual y aplicada (`Colinealidad` frente a `Multicolinealidad`):** tarjetas comparativas contrastando la redundancia de pares (`t-1` con `media_movil_4s`) frente a la combinación lineal exacta de tres variables en `Ensayo 3b` (`impulso_4s_12s = media_movil_4s - media_movil_12s`, `VIF = inf`), explicando cómo esa identidad invertía artificialmente `Cierre de Navidad` (`+$22,501 USD`) y `t-2` (`-0.219`).

  - **Justificación metodológica de `VIF <= 5.0` y tablas de recuperación (`6.3b` $\rightarrow$ `6.4a` $\rightarrow$ `6.4b`):** defensa técnica frente a la matriz de correlación de Pearson (que solo evalúa pares) y frente a `Ridge`/`Lasso` (que encogerían hacia cero los saltos reales en dólares de Navidad y Día de la Madre), cuadro completo del `VIF` inicial (`14` var.) frente al depurado (`11` var., `VIF <= 3.47` calculado solo en entrenamiento), aporte ortogonal de los armónicos de Fourier en `6.4b` (`Sesgo = +$674.68 USD`, `MAE = 14.23%`) y frase síntesis lista para el tribunal.

**Próximos pasos:** utilizar `process/guia_defensa_modelo_y_coeficientes.pdf` como guía completa de defensa técnica y de negocio.

---

## 3. Problemas Encontrados y Resoluciones

| Problema / Incidencia | Causa Raíz | Resolución |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'pandas'` | El notebook se ejecutaba sobre el Python global del sistema (`/usr/bin/python3` v3.9.6) sin entorno virtual ni librerías de ciencia de datos instaladas. | Se creó el entorno virtual `.venv` con Python 3.11, se instalaron las librerías necesarias (`pandas`, `ipykernel`, etc.), se generó `requirements.txt` y se registró el kernel `sales-revenue-env` en Jupyter. |
| Inconsistencia de nombre de notebook (`exploration.ipynb` vs `sales-revenue-jewery.ipynb`) | El archivo fue renombrado en el commit `fff8244` pero la pestaña previa permanecía abierta en el editor. | Se verificó la referencia al archivo canónico [`sales-revenue-jewery.ipynb`](file:///Users/gerardo/Library/CloudStorage/GoogleDrive-gerardo.gonzalez@estudiantes.utec.edu.uy/My%20Drive/SalesRevenueDataScience%20-%20Proyect/sales-revenue-jewery.ipynb). |
| Presencia de texto y comentarios en inglés en el notebook | Celdas iniciales contenían comentarios y encabezados en inglés no alineados con la regla 2 de `Gemini.md`. | Se tradujeron todas las descripciones y comentarios al español respetando la regla de no alterar la estructura de las celdas preexistentes. |
| Outliers ilógicos en `return_lag_days` (hasta 3,225 días) | Registros vinculados a ventas históricas anteriores a la migración del sistema POS (2014-2017) o fechas dummy de origen. | Se aplicó recorte (*capping*) a 90 días con `.clip(upper=90)`, protegiendo el cuadre de ventas netas (`net_sales`) sin distorsionar las métricas de tiempo. |
| `TypeError: 'NoneType' object is not callable` al invocar `display()` en celda 19 | Se ejecutó accidentalmente la asignación `display = None` (procedente de pruebas o autocompletado), sobrescribiendo la función global de IPython en la memoria del kernel. | (Por **gera**) Se eliminó la asignación `display = None`, se ajustó la celda para desplegar directamente el DataFrame `comparativa_outliers` y se añadió explícitamente `from IPython.display import display` en la celda inicial de importaciones para restablecer la referencia. |
| Elevado volumen aparente de nulos (>90%) en variables de devolución y despacho postal | Confusión potencial entre datos faltantes por error y datos ausentes por diseño operativo (*missing by design*). | (Por **gera**) Se demostró que en ventas no hay devolución ni en tiendas presenciales hay código postal de despacho; se aplicó imputación condicional preservando el 100% de las transacciones sin alterar `net_sales`. |
| `NameError: name 'plt' is not defined` al ejecutar visualizaciones en celda 21 | En la celda 2 de importaciones iniciales (Fase 0), `matplotlib.pyplot` se importó con un alias erróneo (`import matplotlib.pyplot as plts` con 's' final en lugar de `plt`). | (Por **gera**) Se corrigió el alias a `import matplotlib.pyplot as plt` en la celda 2 inicial del notebook, alineándolo con las llamadas estándar `plt.subplots()`, `plt.tight_layout()` y `plt.show()`. |
| `gross_sales` vale 0 en todas las líneas de devolución | El sistema de origen solo registra el importe devuelto en `net_sales` (negativo). | (Por **gera**) La tasa de devolución se calcula como importe devuelto (valor absoluto de `net_sales`) sobre la venta bruta de las líneas de venta. |
| Las cifras de control no cuadran por `retail_year` | El documento de referencia totaliza por año calendario, no por año minorista 4-5-4. | (Por **gera**) Se documentó en la sección 4.1.1 del notebook; para cuadrar contra contabilidad se agrega por año calendario de `date`. |
| `retail_calendar_guide.md` describe un año minorista que comienza en febrero | La guía sigue el calendario NRF genérico; en este dataset el mes minorista coincide con el mes calendario (84.7% a 99.2% de las líneas). | (Por **gera**) Documentado en el notebook. Pendiente decidir si se corrige la guía de la habilidad de EDA. |
| `AttributeError: The '.style' accessor requires jinja2` al formatear tablas | `jinja2` no está instalado en `.venv`. | (Por **gera**) Se evitó `DataFrame.style` y se formatearon las tablas con `Series.map`, sin agregar dependencias. |
| `RuntimeError: FT_Load_Glyph ... division by zero` al dibujar ejes logarítmicos | Las etiquetas en notación matemática de los ejes logarítmicos fallan con la tipografía configurada. | (Por **gera**) Se asignó un formateador de moneda explícito (`FuncFormatter`) a los ejes logarítmicos. |
| `margin` distinto de `net_sales - cogs` en 56,950 líneas (2.36%) | Líneas con `cogs` igual a cero (por ejemplo cargos y tarjetas de regalo) registran margen cero pese a tener venta neta ($2.8M). | (Por **gera**) Documentado en la sección 4.3; pendiente marcar o corregir antes de usar el margen como variable. |
| La fecha y la hora del canal web no reflejan el momento de compra | Solo el 3.8% de la venta web cae en fin de semana y el 13.5% de las líneas web figura a la hora 0; parecen registrar el procesamiento del pedido. | (Por **gera**) Documentado en la sección 4.4; el patrón por día y hora se interpreta solo para tiendas físicas. |
| Septiembre de 2026 incompleto en la extracción | Los días 28 a 30 de septiembre de 2026 casi no tienen líneas (0, 1 y 13). | (Por **gera**) Las comparaciones de 2026 se cortan en la semana minorista 38, que está completa; septiembre queda subestimado en la serie mensual. |
| El EDA de Camilo filtraba `markdown > 0` y el histograma salía vacío | `markdown` se registra con signo negativo. | (Por **gera**) No se trasladó ese gráfico; la distribución de `markdown` está en los descriptivos de la sección 4.2.1. |
| `RuntimeError: failed to load glyph` al dibujar etiquetas pequeñas | La tipografía configurada falla con tamaños de fuente de 8 puntos a baja resolución. | (Por **gera**) Las etiquetas de las secciones nuevas usan un tamaño mínimo de 9 puntos. |
| `return_lag_days` confundía nulos con devoluciones del día cero | El recorte sobrescribía la columna original y la imputación posterior convertía los nulos estructurales en `0.0`. | (Por **gera**) Se conservó la columna original y se creó `return_lag_days_analisis` únicamente en la vista de devoluciones. |
| Comparaciones interanuales con cortes de 38 y 39 semanas | Una sección usaba la semana máxima disponible y otra validaba que tuviera siete fechas. | (Por **gera**) Se centralizó `SEMANA_CORTE_COMPARABLE` en la semana 38; la semana 39 se identifica como parcial. |
| Eliminación incondicional de columnas supuestamente vacías | El código asumía que las tres columnas continuarían nulas en futuras extracciones. | (Por **gera**) Se añadieron validaciones de existencia y conteo no nulo antes de ejecutar `.drop()`. |
| Salida guardada con error de `boxplot` bajo Python 3.9 | Los metadatos apuntaban al kernel genérico y las salidas no representaban el entorno `.venv`. | (Por **gera**) Se restauró `sales-revenue-env`, se fijó Python 3.11.16 en los metadatos y se reejecutó el notebook completo sin errores. |
| Textos y etiquetas con alcances ambiguos o desactualizados | Persistían referencias a 39 semanas y las etiquetas no distinguían importes por línea, tickets sin devoluciones, rezagos informados o envíos con ZIP válido. | (Por **gera**, Fase 8) Se revisaron títulos, descripciones, leyendas y conclusiones para declarar el período y la población de cada resultado, conservando los cálculos. |
| Nombre de la empresa visible en textos, código y resultados | Las columnas de marca y ubicación conservaban directamente las etiquetas de origen. | (Por **gera**, Fase 11) Se aplica anonimización al cargar, antes de cualquier salida, y se verificó que el notebook no contenga referencias visibles al nombre. |
| El bosque aleatorio mejora validación pero empeora en prueba | La ventana final contiene un patrón distinto al período de validación y el candidato no generaliza mejor que la referencia estacional. | (Por **gera**, Fase 12) Se aplicó una compuerta de promoción sobre prueba; la referencia conserva el estado de campeón y el candidato queda registrado para el análisis de errores. |
| `SyntaxError: unterminated string literal` en línea 73 de la celda 78 | Al serializar la celda 78 a JSON en disco, la secuencia `\n` dentro de `f'{etiq}\n({pct:.1f}%)'` se expandió como salto de línea literal partiéndola en dos elementos de `source`. | (Por **gera**, Fase 48) Se restauró la secuencia escapada `\n` en una única línea dentro de la celda 78 y se verificó con `ast.parse` la totalidad de las celdas de código del notebook. |

---

## 4. Próximos Pasos y Acciones Pendientes

- [ ] **Ingeniería de características adicional (propuestas de las notas de Camilo, respaldadas por la Fase 4):**
  - Calendario: validar con más ventanas los indicadores de Navidad, San Valentín y Día de la Madre ya implementados, y evaluar el número de semanas del mes minorista.
  - Atributos del local: días con ventas y señales verificadas de apertura o cierre; la antigüedad observada ya forma parte del primer modelo.
  - Tasas en lugar de importes: descuento sobre venta bruta, margen sobre venta neta y devoluciones sobre venta bruta.
- [ ] **Modelado y MLOps:**
  - Ampliar la evaluación del [alcance 2022–2025](alcance_modelado_2022_2025.md) a más ventanas y ubicaciones, comparando MAE y RMSE en las mismas semanas.
  - Analizar los errores de regresión lineal y boosting por ubicación, semana y evento comercial.
  - [x] Evaluar validación temporal con ventanas sucesivas antes de ampliar la búsqueda de modelos (`TimeSeriesSplit` de 5 pliegues en Fase 46).
  - [x] Comparar los modelos con la referencia estacional en ventanas temporales adicionales.
- [ ] **Análisis del EDA aún no realizados:** cohortes de clientes (crecimiento interanual con `ly_date_key` y descomposición/autocorrelación semanal completados en Fase 46; concentración de Pareto 80/20 de subclases, clases y marcas completada en Fase 50).
- [ ] **Decisiones pendientes:**
  - Corregir o no `retail_calendar_guide.md` (el año minorista de este dataset comienza en enero).
  - Tratamiento de las líneas con costo cero antes de analizar margen.
  - `markdown` de 2022 conserva el cálculo de la extracción anterior; volver a extraer 2022 con la consulta actual o excluir ese año al analizar `markdown`.
  - Confirmar con el negocio qué evento explica el pico de las semanas 30 y 31 (finales de julio).
  - Confirmar si la fecha del canal web es la de compra o la de procesamiento del pedido.
- [ ] **Control Git:**
  - Mantener commits siguiendo el formato `Fase <n> : <descripción>`.
  - La Fase 6 se trabajó en la rama `camilo` por indicación de Gerardo y luego se fusionó en `gera` y `main`; mantener las tres ramas sincronizadas.

### Fase 75: Presentación de ventas para la exposición de 15 minutos (gera, 28/11/2026)

Se actualizó la copia de Google Slides y se exportaron el PowerPoint y el PDF a `presentacion/`.

La exposición recorre 14 láminas y reserva tres anexos para Git, ideas y estructura. Las notas pautan 14 minutos de exposición.

Se incorporaron gráficos guardados en el notebook: estacionalidad semanal de la empresa, ensayos de Williamsburg antes y después de agregar el calendario y presupuesto mensual de 2025.

La exposición distingue las exclusiones contables de la limpieza posterior y la predicción semanal de la proyección efectuada al cierre de 2024.

Se verificaron las 17 láminas del archivo y las 17 páginas de notas del PowerPoint. No se modificaron el notebook, los datos ni el saldo contable.

Próximo paso: ensayar el pase entre expositores después de la lámina 07.

---

### Fase 76: Incorporación de Guía Visual Clara y Concisa de `4.7` y `4.8` en PDF de Defensa (Aplicado por **gera**, 28/11/2026)

- [x] **Inclusión de las subsecciones visuales `2.2` (`4.7`) y `2.3` (`4.8`) en [`guia_defensa_modelo_y_coeficientes.pdf`](guia_defensa_modelo_y_coeficientes.pdf):**
  - **Diseño de lectura rápida y ordenada (adaptado para TDAH):** bloques cortos sin párrafos densos, tira secuencial de los `5` pasos de `4.7`, grilla `2×2` en espejo con los `4` paneles de descomposición y autocorrelación (`↖ Serie/Tendencia`, `↗ Estacionalidad/Residuo`, `↙ ACF`, `↘ PACF`) y recuadros de `15` segundos listos para exposición.

  - **Síntesis visual de `4.8` antes del modelado:** tarjetas y tabla corta destacando la relación lineal con `t-1` más escalones festivos, la caída de correlación de `t-52` de `0.932` (empresa) a `0.332` (tienda individual madura) y el conteo de solo `7` repeticiones por feriado que explica la ventaja de `OLS` frente a `Boosting`.

**Próximos pasos:** utilizar las páginas visuales de `4.7` y `4.8` como apoyo directo de lectura rápida durante el repaso y la defensa.

---

### Fase 77: Elaboración de Bitácora Ejecutiva de Trabajo en Word para Entrega Docente (Aplicado por **gera**, 28/11/2026)

- [x] **Creación del documento editable [`bitacora_trabajo_entrega_docente.docx`](bitacora_trabajo_entrega_docente.docx) (4 páginas A4):**

  - **Síntesis cronológica en seis etapas (`Sección 1`):** consolida las 76 fases ejecutadas entre el `04/09/2026` y el `28/11/2026` por Gerardo González y Camilo, vinculando cada tramo con sus entregables y hallazgos verificables.

  - **Ingeniería reproducible y gobernanza (`Sección 2`):** documenta el entorno aislado en Python 3.11 (`.venv`, kernel `sales-revenue-env`), el flujo colaborativo en Git (`gera`, `camilo`, `gera_playground` y `main`), las validaciones automáticas con `assert` y el uso gobernado de agentes bajo [`AGENTS.md`](../AGENTS.md).

  - **Evolución de datos, limpieza contable y EDA (`Secciones 3 y 4`):** detalla las tres iteraciones de extracción desde BigQuery hasta alcanzar `3,481,156` filas limpias (`net_sales = $392,170,429.26 USD`, `Delta: $0.00`), el tratamiento semántico de las `14` variables con nulos, la anonimización comercial y la separación del EDA (`2018–2025`, `3,148,642` líneas) en comprensión de negocio y diagnóstico estadístico previo al modelado.

  - **Recorrido experimental, descartes y validación final (`Secciones 5 y 6`):** explica por qué se descartaron `Random Forest` multi-tienda, `KNN`, `DecisionTree`, `Holt-Winters`, `Ridge` y el modelo colineal de `14` variables (`VIF = inf`), contrastando la secuencia controlada en `Williamsburg` (`OLS Base + Calendario` con `-20.27%` de mejora en `MAE` y liderazgo en `TimeSeriesSplit` con `13.92%`, y `OLS VIF <= 5 + Fourier` con `14.23%` semanal y escalamiento en `2025` hasta `+0.60%` anual).

- [x] **Validación técnica y documental:**

  - Se verificó el esquema OpenXML (`validate.py`: `All validations PASSED!`), la ausencia total de referencias al nombre comercial real de la empresa y la consistencia exacta de cifras frente a [`sales-revenue-jewery.ipynb`](../sales-revenue-jewery.ipynb).

  - No se modificaron datos, código del notebook ni el balance contable consolidado (`$392,170,429.26 USD` / `$287,699,163.91 USD` en el tramo `2022–2026`).

**Próximos pasos:** revisar visualmente `process/bitacora_trabajo_entrega_docente.docx` en Word antes de su envío final a los docentes.

---

### Fase 78: Reenfoque de la Bitácora Word hacia la Evolución del Notebook, `process.md` y Commits Git (Aplicado por **gera**, 28/11/2026)

- [x] **Reescritura integral de [`bitacora_trabajo_entrega_docente.docx`](bitacora_trabajo_entrega_docente.docx) (4 páginas A4) centrada en la trazabilidad de cambios:**

  - **Metodología de seguimiento (`Sección 1`):** enlaza explícitamente [`process/process.md`](process.md) (`76` fases) con el historial Git (`188` commits totales, `115` sobre [`sales-revenue-jewery.ipynb`](../sales-revenue-jewery.ipynb) y `7` fusiones entre `gera`, `camilo`, `gera_playground` y `main`), el entorno `.venv` Python 3.11 y la gobernanza en [`AGENTS.md`](../AGENTS.md).

  - **Curva de evolución física del notebook (`Sección 2`):** tabla de `12` hitos con fecha, commit, fase y conteo real de celdas desde `exploration.ipynb` (`9` celdas en `e9a35cd`) hasta el cierre de `sales-revenue-jewery.ipynb` (`176` celdas: `76` de código y `100` Markdown en `3255e99`), destacando también las podas deliberadas (`108` $\rightarrow$ `85` en Fase 31 y `117` $\rightarrow$ `107` en Fase 65).

  - **Bitácora cronológica de cambios con hashes verificables (`Sección 3`):** recorrido en seis tramos (`3.1` a `3.6`, Fases `0` a `76`) citando los commits exactos que explican cada cambio en el notebook, los datos y los modelos.

  - **Incidencias reales e inventario de cierre (`Secciones 4 y 5`):** tabla de problemas técnicos resueltos documentados en `process.md` (kernel Python 3.9 vs. 3.11, nulos de `return_lag_days`, recálculo de `markdown`, desfase `371` vs. `364` días, sobreajuste y `VIF = inf`, errores de serialización/sintaxis) y cuadro final de verificación (`3,481,156` filas, `37` columnas y `$392,170,429.26 USD`).

- [x] **Validaciones ejecutadas:**

  - Esquema OpenXML aprobado (`validate.py`: `All validations PASSED!`), `100 %` de los hashes citados verificados contra el repositorio Git, cero referencias confidenciales y sin cambios sobre el notebook ni el balance contable.

**Próximos pasos:** revisar el archivo final en Word antes de su entrega docente.

---

### Fase 79: Incorporación de Tarjetas Visuales de Variables de Historia, Fourier y Secciones `6.5` a `6.8` en Guía PDF (Aplicado por **gera**, 29/11/2026)

- [x] **Ampliación de la Sección 3 (`Subsecciones 3.2 y 3.3`) en [`guia_defensa_modelo_y_coeficientes.pdf`](guia_defensa_modelo_y_coeficientes.pdf) con diseño claro y conciso:**
  - **Guía `3 Quedan vs. 3 Salen` y Fourier (`3.2`):** tarjetas paralelas separando las `3` variables históricas conservadas (`t-2`, `volatilidad_4s`, `impulso_4s_12s`) de las `3` medias móviles eliminadas por redundancia (`MM4s`, `MM12s`, `MM8s`, todas con `shift(1)` sin fuga de datos), más el bloque visual `Interruptores vs. Ola del Mar` para explicar los `4` armónicos ortogonales de Fourier (`cos_1 = -$5,500 USD`, `R²` mensual `0.75`).

  - **Recorrido visual `6.5` a `6.8` (`3.3`):** grilla `2×2` con la prueba de alineación `364` frente a `371` días (`6.5`, `-14.1%` en referencia anual y `-1.5%` en `OLS`), los `3` chequeos de robustez de `6.6` (`69` semanas, `TimeSeriesSplit` con `13.92%` y las `4` sedes maduras), la aplicación puntual de San Valentín `2025` y simulador (`6.7`, `0.59%` de error en `OLS Base + Cal.`) y la proyección ciega completa de `2025` por horizontes (`6.8`, `17.21%` semanal $\rightarrow$ `9.75%` mensual $\rightarrow$ `7.46%` trimestral $\rightarrow$ `-0.16% / +0.60%` anual).

**Próximos pasos:** utilizar `process/guia_defensa_modelo_y_coeficientes.pdf` como guía visual integral durante la exposición.

---

### Fase 80: Creación en PDF Independiente de la Línea Secuencial de Defensa de 15 Minutos (Aplicado por **gera**, 29/11/2026)

- [x] **Elaboración del documento independiente [`linea_defensa_15min.pdf`](linea_defensa_15min.pdf) (3 hojas de lectura lineal rápida):**
  - **Hojas 1 y 2 — Línea recta cronológica (`Láminas 01 a 14`, `Min 0:00` a `14:30`):** carril vertical numerado alineado 1 a 1 con las `14` láminas de [`ventas_joyeria_15min.pptx`](../presentacion/ventas_joyeria_15min.pptx), separado en Parte 1 (`Datos, Contabilidad y EDA`, `01` a `07`) y Parte 2 (`Modelado, Validación y Aplicaciones`, `08` a `14`), con palabras y cifras ancla resaltadas para lectura sin sobrecarga visual.

  - **Hoja 3 — Escudo de preguntas del tribunal y tabla relámpago:** cuatro tarjetas cortas con analogías directas para responder sobre el `R²` por sede (`SOHO 0.05` con `MAE 15.3%` como ruta recta frente a `Web 0.85` como montaña rusa y `Wedding Annex -0.18` por citas aleatorias), `VIF <= 5` frente a Pearson y `Ridge`/`Lasso`, cambio de signo de `Cierre de Navidad` con y sin `t-1`, y `Fourier` / ventaja de `OLS` frente a `GradientBoostingRegressor`.

**Próximos pasos:** imprimir las 3 hojas de `process/linea_defensa_15min.pdf` como apoyo directo de escritorio durante la defensa de 15 minutos.







### Fase 81: Defensa oral del proyecto (gera, 02/12/2026)

Se adaptaron las 14 láminas de la guía de defensa a una exposición oral de 14:30 minutos, con 30 segundos de margen y pase al segundo expositor en el minuto 7.

Se retiraron las láminas de organización y se verificaron las 14 páginas renderizadas y las 14 notas de orador.

La presentación editable y su PDF se guardaron como defensa_joyeria_15min en presentacion/ para distinguirlos del PowerPoint anterior abierto en el equipo.

No se alteraron datos ni código del notebook. Próximo paso: ensayar el pase entre la estacionalidad y la evaluación temporal.


### Fase 82: Ampliación del EDA para la defensa (gera, 02/12/2026)

La lámina 6 contrasta recurrencia, participación en las ventas y concentración del catálogo. La lámina 8 compara la correlación de Pearson de los rezagos semanal y anual en la empresa y la mediana de cuatro sedes.

Se sustituyó la recomendación por el EDA previo al modelado y el cierre pasó a la proyección de 2025. Se revisaron las láminas renderizadas, las salidas guardadas del notebook y las exportaciones. Se mantienen 14 láminas y 14:30 de exposición.

El notebook y sus datos no se editaron. Próximo paso: ensayar el pase del minuto 7.

---

### Fase 83: Rediseño Integral de la Presentación de 15 Minutos con Enfoque de Ciencia de Datos y Machine Learning (Aplicado por **gera**, 03/12/2026)

- [x] **Reestructuración narrativa y técnica en [`defensa_joyeria_15min.pptx`](../presentacion/defensa_joyeria_15min.pptx) y [`defensa_joyeria_15min.pdf`](../presentacion/defensa_joyeria_15min.pdf) (`14` láminas principales + `3` anexos Q&A):**

  - **Compactación de ingeniería de datos (`Lámina 03`):** fusión del flujo `BigQuery → Auditoría de nulos (missing by design) → Serie semanal W-SAT 4-5-4` en una sola lámina trazable con verificación explícita del invariante contable (`USD 392.170.429,26`, `Δ = USD 0,00`).

  - **Puente estadístico EDA → Modelo (`Láminas 04 a 06`):** incorporación de la asimetría de canales (`Web 68,5 %`, `IVE Q4 = 1,59` vs. `1,23`), madurez (`4` de `13` sedes `≥ 100` semanas), gráfico dual de estacionalidad `2018–2025` + `PACF` (`t-1 = 0,82`, `t-52 = 0,32`), caída de `t-52` de `0,93` a `0,33` al nivel de tienda y escasez muestral de feriados (`7` ocurrencias en `7` años) con corte exacto de expositor en el minuto `7:00`.

  - **Rigor metodológico de Machine Learning (`Láminas 07 a 13`):** protocolo anti-*data leakage* (`80/20`, `shuffle=False`, `shift(1)` y corrección de `364` días frente a la semana `53` de `2024`), curvas comparadas de Ensayo 1 vs. Ensayo 2 (`-20,3 %` MAE, `R² = 0,64`), diagnóstico de multicolinealidad exacta (`VIF = ∞` en `6.3b`), poda iterativa `VIF ≤ 5` en entrenamiento (`VIF ≤ 3,47`), ondas ortogonales de Fourier, interpretación en dólares y control de *overfitting* (`Prueba/Entreno = 0,80x` en `OLS` frente a `1,40x` en `GradientBoostingRegressor`), validación `TimeSeriesSplit` (`13,92 %`), comparación en las `4` sedes maduras contra `t-52` y aplicaciones semanal (`0,59 %` en San Valentín) y presupuestaria anual (`9,75 %` mensual con `R² = 0,75` y `+0,60 %` anual).

  - **Cierre de producción (`Lámina 14`), Anexos técnicos (`A1–A3`) y guion sincronizado:** arquitectura dual de despliegue más estrategia de transferencia en panel para las `9` tiendas jóvenes (`< 100` semanas), `3` láminas de respaldo (`Git/reproducibilidad`, tabla completa `VIF` y lectura de `R²`/cambio de signo sin `t-1`), notas de orador en las `17` láminas y actualización de [`linea_defensa_15min.pdf`](linea_defensa_15min.pdf).

- [x] **Incidencias detectadas y resueltas durante la auditoría visual:**

  - Se corrigió una expresión con signos `$` en el gráfico de curvas del Ensayo 1 que activaba cursiva matemática en `Matplotlib`, se ajustó el factor de amortiguamiento `(0,65 + 0,35 × ratio_cierre)` de la Sección `6.8` para reproducir al centavo las barras mensuales de `2025`, y se eliminó un solapamiento vertical en la columna izquierda de la Lámina `06`.

- [x] **Verificación final:** validación estructural `OOXML` aprobada (`106` entradas, `17` láminas + `17` notas de orador, `0` referencias confidenciales), sin modificaciones sobre `sales-revenue-jewery.ipynb` ni sobre los saldos contables consolidados.

**Próximos pasos:** ensayar la exposición cronometrada con el pase en la Lámina `06` (`Min 07:00`) utilizando las notas del `.pptx` o las `3` hojas de `process/linea_defensa_15min.pdf`.



### Fase 84 · Auditoría y sincronización de la defensa de 15 minutos (gera, 03/12/2026)

- Se tomó como base el PowerPoint local, que ya contenía correcciones posteriores a la Fase 83, y se cotejaron las 14 láminas principales, los 3 anexos y el guion con el notebook.

- La portada muestra 3.148.642 líneas y USD 346.748.552,11 netos, redondeados para el período de análisis 2018–2025.

- La ingeniería de datos distingue la extracción 2018–2026, el tratamiento de las 14 columnas con nulos y el corte analítico, con los porcentajes correctos de `CLIENTE_ANONIMO`.

- Se identificaron las tasas de devolución por importe y por líneas, y se corrigieron la tabla de ensayos 6.3–6.4, la dispersión de `TimeSeriesSplit` en USD y los antecedentes del caso San Valentín.

- Se regeneraron las curvas de prueba, el PACF, los efectos de OLS y la proyección mensual con datos calculados al ejecutar el notebook.

- El eje del PACF incluye t-53 (−0,41), y el coeficiente t-52 de OLS + Fourier figura como +0,0655 a cuatro decimales según el ajuste (+0,065459).

- Al volver a calcular el VIF sobre entrenamiento se obtuvo 3,47 en el modelo reducido 4a y 3,86 después de agregar Fourier en 4b.

- La lámina 11 incorpora ocho barras editables para comparar el ganador de cada sede con t-52 y muestra su venta real media semanal.

- Se aligeró el texto de exposición y se trasladó el detalle a las notas, con las 14 intervenciones previstas y el pase de expositor a las 7:00.

- La primera revisión abrió en Keynote y activó una reparación en PowerPoint. Se volvió a exportar el PPTX desde Keynote y PowerPoint abrió la versión final sin solicitar reparación.

- El PDF de proyección salió directamente del PPTX final en PowerPoint. El guion registra los mismos tiempos y resultados en tres hojas A4.

- Se revisaron las 17 láminas renderizadas, las 17 notas de orador, los rótulos de las figuras y la paginación del guion.

- Se ejecutaron las celdas de código del notebook en `.venv`, con la conciliación final de USD 392.170.429,26 en la base 2018–2026 y una variación de USD 0,00 en el tratamiento de nulos.

- El notebook y los datos fuente conservaron su contenido original.

**Próximo paso:** ensayar los dos bloques cronometrados con el guion impreso y el pase al minuto 7:00.

### Fase 85 · Retiro del anexo de reproducibilidad de la defensa (gera, 03/12/2026)

- Se retiró la lámina «Cómo reproducir los resultados» y su nota del orador del PowerPoint.

- Se renumeraron los dos anexos técnicos y se actualizaron las referencias del cierre y del guion.

- Se exportó el PDF en PowerPoint y se verificaron las 14 láminas principales, los 2 anexos, las 16 notas y las 3 hojas del guion.

- La revisión se limitó al material de exposición y la bitácora. Las fuentes de datos y el notebook conservaron su contenido.

**Próximo paso:** ensayar con la versión de 16 láminas y el mismo pase de expositor al minuto 7:00.

### Fase 86 · Reorganización de la defensa según el notebook (gera, 03/12/2026)

- Se ordenaron las 14 láminas principales en seis secciones: contexto, datos, análisis exploratorio, ingeniería de variables, modelado iterativo y validación, y aplicaciones.

- El análisis exploratorio separa el negocio, la estacionalidad y las señales por sede. Se volvieron a generar las figuras temporales con los resultados del notebook.

- La comparación entre OLS, Boosting y las referencias se presenta en el primer ensayo. La verificación de 364 frente a 371 días se presenta en la posición de la sección 6.5 del notebook.

- Los detalles de coeficientes y del cociente de error entre prueba y entrenamiento quedaron en las notas. La presentación dedica los dos anexos a VIF, R² y coeficientes.

- Se sincronizaron las 16 notas, la exportación de 16 páginas y el guion de tres hojas A4. El pase de expositor quedó al minuto 7:00 y el cierre al 15:00.

- PowerPoint abrió el archivo y agotó el tiempo de respuesta al exportar. El PDF final se generó en Keynote desde el mismo PPTX y se cotejaron el orden, los títulos, las cifras y la disposición de las láminas.

- Se ejecutó el notebook en `.venv`, con el mismo saldo histórico de USD 392.170.429,26 y una variación de USD 0,00 en el tratamiento de nulos.

**Próximo paso:** ensayar con el guion actualizado para ajustar el ritmo al tiempo total de 15 minutos.

