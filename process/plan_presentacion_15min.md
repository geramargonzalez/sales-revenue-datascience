# Plan de presentación de 15 minutos (clase de ciencia de datos)

Documento de traspaso: quien lo implemente no necesita más contexto que este archivo, el notebook y los dos archivos de `presentacion/`.

Elaborado por **gera** el 28/11/2026.

---

## 1. Encargo

Armar una versión de 15 minutos de la presentación del proyecto para exponer en una clase de ciencia de datos.

Debe cubrir, en este orden: origen de los datos, limpieza, análisis exploratorio, ensayos del modelo, predicciones y conclusiones.

Debe conservar el estilo visual de la presentación existente.

No debe extenderse: 14 láminas, una idea por lámina, y el detalle se dice en voz alta.

### Insumos

| Insumo | Ubicación | Uso |
| :--- | :--- | :--- |
| Notebook | `sales-revenue-jewery.ipynb` | Única fuente de cifras |
| Presentación original (17 láminas) | `presentacion/plantilla_estilo_original.pptx` | Base de estilo; se edita una copia, nunca este archivo |
| Vista de referencia | `presentacion/presentacion_original.pdf` | Para comparar el resultado con el original |
| Original en Google Slides | ID `1GeRsyai0zNqn4K9PUGFC437R4Mi5RwFBPkj15_NAQlo` | No modificar |
| Copia en Google Slides (sin editar) | ID `1AMDK8oV_doGNVFTnkMUllSuO2Ag604vhCz_-9nHJ938` | Destino alternativo si hay navegador conectado |

### Entregable

`presentacion/ventas_joyeria_15min.pptx`, que Gerardo sube a Drive y abre con Google Slides.

---

## 2. Criterio para una clase de ciencia de datos

El público evalúa el método, no el negocio.

Cada lámina debe dejar ver una decisión metodológica y su evidencia.

Las cinco decisiones que la clase tiene que llevarse:

1. La limpieza se audita contra un invariante contable: 0 filas eliminadas y USD 0,00 de variación.

2. Un nulo no siempre significa lo mismo: se trata según la variable y el tipo de operación.

3. La partición es cronológica y todas las variables usan solo información conocida al cierre de la semana anterior (sin fuga de datos).

4. Cada ensayo cambia una sola cosa sobre las mismas 69 semanas de prueba, y siempre se compara contra referencias ingenuas.

5. Menor error no implica mejor modelo: el ensayo con menor MAE tenía coeficientes con signo invertido por multicolinealidad.

Las láminas 14, 15 y 16 del original (Git, proceso y estructura de agentes) salen del flujo y quedan como anexo.

La lámina 09 del original (cómo leer las métricas) se elimina: en esta clase se asume conocido y basta una nota al pie.

---

## 3. Estilo a conservar

| Elemento | Valor |
| :--- | :--- |
| Tamaño | 16:9 (`9144000 × 5143500` EMU) |
| Tipografía | Georgia en títulos y cifras grandes; sans (Arial) en cuerpo |
| Fondo claro | `F5F2EB` |
| Verde oscuro | `263D35` (títulos, cifras, fondo de la portada y del cierre) |
| Dorado | `A28551` (etiqueta de sección, cifra destacada, filete de las filas) |
| Gris de texto | `626962` |
| Tonos de apoyo | `D9C79F`, `D7D1C5`, `EEE9DF`, `E8E2D6`, `FFFFFF` |
| Encabezado | Etiqueta `NN · SECCIÓN` en mayúsculas doradas, línea fina y anillos arriba a la derecha |
| Pie | Nota pequeña a la izquierda y número de lámina a la derecha |
| Números | Formato en español: `3.148.642`, `31,1 %`, `USD 10.612` |

### Composiciones disponibles en el original

| Clave | Composición | Lámina original que la contiene |
| :--- | :--- | :--- |
| A | Portada partida con ilustración del anillo | 01 |
| B | Pregunta grande y tres columnas | 02 |
| C | Cifra gigante con indicadores secundarios | 03 |
| D | Tabla de cuatro filas (etiqueta en negrita y descripción) | 04, 10, 11 |
| E | Dos cifras grandes con línea destacada debajo | 05, 12, 13 |
| F | Barra partida entrenamiento y prueba | 06 |
| G | Dos tarjetas comparadas | 07, 08 |
| H | Cuatro pasos numerados con recuadro inferior | 15 |
| I | Cierre sobre fondo oscuro con tres puntos | 17 |

Las láminas nuevas se crean duplicando una lámina original y reemplazando su texto; no se diseña nada desde cero.

---

## 4. Guion lámina por lámina

Los textos están listos para pegar.

"Base" indica qué lámina del original se reutiliza o duplica.

En todas hay que renumerar la etiqueta `NN ·` y el número del pie.

### 01 · Contexto (0:30)

- **Base:** original 01, sin cambios.

- **Decir:** empresa de joyería de Nueva York, tiendas físicas y canal web, datos anonimizados.

### 02 · Objetivo y alcance (0:45)

- **Base:** original 02, sin cambios.

- **Decir:** variable objetivo `net_sales` semanal por ubicación; problema de regresión con dependencia temporal.

- **Fuente:** celda 2 (`0.1`).

### 03 · Origen de los datos (1:00) — NUEVA

- **Base:** duplicar original 15 (composición H).

- **Etiqueta:** `03 · ORIGEN DE LOS DATOS`

- **Título:** De BigQuery a un único archivo

| Paso | Encabezado | Texto |
| :--- | :--- | :--- |
| 01 | BigQuery | Tabla de recibos de venta · 40 columnas |
| 02 | 2022–2026 | Dos extracciones conciliadas al centavo |
| 03 | 2018–2021 | 1.045.686 líneas con el mismo esquema |
| 04 | Archivo final | 3.512.042 líneas, sin identificadores repetidos |

- **Recuadro inferior:** Cada fila es una línea de ticket: ventas y devoluciones en USD, de enero de 2018 a septiembre de 2026.

- **Pie:** Consulta en documentation/query.sql · Las filas se unieron sin transformar valores.

- **Decir:** al superponer las dos extracciones de 2023–2026, las ventas netas coincidieron al centavo; la única diferencia fue el recálculo de `markdown`, por eso el de 2022 no es comparable.

- **Fuente:** celda 2 (`0.2`).

### 04 · Limpieza (1:15) — NUEVA

- **Base:** duplicar original 04 (composición D).

- **Etiqueta:** `04 · LIMPIEZA`

- **Título:** Limpiar sin perder un dólar

| Fila | Texto |
| :--- | :--- |
| Exclusiones contables | 30.622 líneas ignoradas por contabilidad y 264 anulaciones. |
| Valores faltantes | 14 variables con nulos, tratados según su significado. |
| Imputación | Etiquetas explícitas; no se inventan clientes ni se descartan filas. |
| Control de cierre | 0 filas eliminadas y USD 0,00 de variación sobre USD 392,17 millones. |

- **Pie:** 3.481.156 líneas en la base contable · De 40 a 37 columnas: tres estaban 100 % vacías.

- **Decir:** tres tipos de nulo (columna vacía en origen, nulo estructural, ausencia real); ejemplo: `ship_to_postal` es nulo en el 94,69 % de las líneas de tienda y en el 0,95 % de las web; el rezago de devolución conserva sus nulos porque desconocido no es cero.

- **Fuente:** celdas 18, 25, 28 y 33 (`3.1` a `3.5`).

### 05 · Base de análisis (0:45)

- **Base:** original 03, sin cambios de contenido.

- **Decir:** 2026 se deja fuera con una vista, sin borrar filas, porque está incompleto.

- **Fuente:** celdas 35 y 36.

### 06 · EDA: negocio (1:15)

- **Base:** original 04, sin cambios de contenido.

- **Corrección visual:** la última fila (`Geografía web`) desborda a dos líneas en el original; acortar a "96,4 % de las líneas de venta con ZIP válido de EE. UU."

- **Decir:** concentración tipo Pareto; la tasa de devolución es 16,9 % en tienda y 3,7 % en web; las devoluciones se conservan porque afectan el ingreso neto.

- **Fuente:** celdas 52, 61 y 66.

### 07 · EDA: estacionalidad (1:15)

- **Base:** original 05.

- **Cambio:** reemplazar la línea destacada inferior por: La venta de una semana se parece a la de la semana previa (0,82) y a la de hace 52 semanas (0,72).

- **Pie:** 2018–2025 · Autocorrelación de la serie semanal de la empresa, 416 semanas.

- **Decir:** este hallazgo define las dos primeras variables del modelo; el dato de devoluciones de enero (15,1 %) pasa a mencionarse en voz alta.

- **Fuente:** celda 97 (`ACF = 0.823` en `t-1` y `0.720` en `t-52`).

### 08 · Protocolo temporal (1:00)

- **Base:** original 06, sin cambios de contenido.

- **Cambio en el pie:** Un pronóstico por semana y ubicación · Variables conocidas al cierre anterior · Rezago anual de 364 días exactos.

- **Decir:** sin mezcla aleatoria; la prueba incluye dos Navidades; emparejar por semana minorista desplaza un año de 53 semanas a 371 días y sube el error de la referencia anual de 22,90 % a 26,65 %.

- **Fuente:** celdas 108, 112 y 147.

### 09 · Ensayos 1 y 2: el calendario (1:30)

- **Base:** original 07 (composición G), que absorbe la original 08.

- **Etiqueta:** `09 · ENSAYOS DEL MODELO`

- **Título:** ¿Cuánto aporta el calendario?

- **Tarjetas:** sin cambios (`USD 13.309` y `USD 10.612`).

- **Línea nueva bajo las tarjetas (copiar el estilo de la línea "Diferencia" de la original 08):** Con las mismas ocho variables, el boosting de árboles queda en USD 12.636.

- **Pie:** Williamsburg · Mismas 69 semanas de prueba · MAE = error absoluto medio · Referencia de hace un año: USD 16.873.

- **Decir:** el salto más grande del proyecto (−20,3 %); cada campaña ocurre una vez al año, así que la lineal estima un salto directo (Previa de Navidad +USD 50.820) y los árboles casi no la ven.

- **Fuente:** celdas 120, 125 y 127.

### 10 · Ensayos 3 y 4: más variables (1:15)

- **Base:** original 10 (composición D).

- **Título:** Menor error no siempre es mejor modelo

| Fila | Texto |
| :--- | :--- |
| Calendario + historia | USD 10.212 · 14 variables · coeficientes con signo invertido |
| Tras quitar redundancia | USD 10.492 · 11 variables (VIF ≤ 5) |
| Con ciclos de Fourier | USD 10.489 · 15 variables |
| Cinco cortes temporales | Menor MAE medio: base + calendario, USD 12.708 |

- **Pie:** sin cambios, agregando al final: Error en prueba ÷ entrenamiento: lineal 0,80–0,87 · boosting 1,21–1,40.

- **Decir:** el coeficiente de Cierre de Navidad pasó de −USD 27.038 a +USD 22.501; una variable era combinación exacta de otras dos (VIF infinito); se prefirió el modelo interpretable.

- **Fuente:** celdas 132, 134, 137, 139, 144 y 154.

### 11 · Validación en cuatro ubicaciones (1:00)

- **Base:** original 11, sin cambios.

- **Decir:** el método se sostiene fuera de la tienda con la que se diseñó; la tienda de bodas, con ventas chicas y volátiles, sigue en 49,87 %, y es el límite declarado del modelo.

- **Fuente:** celda 158.

### 12 · Predicción semanal (0:45)

- **Base:** original 12, sin cambios.

- **Decir:** una semana de campaña pronosticada con 0,59 % de error frente a 21,22 % de repetir el año anterior.

- **Fuente:** celda 163.

### 13 · Predicción de 2025 por horizonte (1:15)

- **Base:** duplicar original 11 (composición D) y eliminar la original 13.

- **Etiqueta:** `13 · PREDICCIÓN ANUAL`

- **Título:** El error baja al agregar semanas

| Fila | Texto |
| :--- | :--- |
| Semanal | 17,21 % de error medio |
| Mensual | 9,75 % |
| Trimestral | 7,46 % |
| Anual | +0,60 % · USD 3,702 millones frente a 3,680 reales |

- **Pie:** Williamsburg · Lineal con Fourier · Proyección de las 52 semanas hecha con información al cierre de 2024.

- **Decir:** los errores semanales se compensan al sumar; un total anual casi exacto convive con semanas mal pronosticadas, por eso se informan los dos.

- **Fuente:** celda 168.

### 14 · Conclusiones (1:15)

- **Base:** original 17, sin cambios de contenido.

- **Decir:** modelo simple y bien especificado antes que uno complejo; el valor estuvo en las variables y en la validación; próximos pasos, probar en semanas nuevas y en tiendas con poco historial.

- **Fuente:** celdas 169, 170 y 171.

### Tiempo total

14:45, con 15 segundos de margen.

### Anexo (después de la lámina 14, no se presenta)

Originales 14, 15 y 16, en ese orden y sin cambios, con la etiqueta de sección precedida por `ANEXO ·`.

---

## 5. Reparto sugerido entre presentadores

| Presentador | Láminas | Tiempo |
| :--- | :--- | :--- |
| Primero | 01 a 07 (datos, limpieza y EDA) | 6:45 |
| Segundo | 08 a 14 (modelos, predicciones y conclusiones) | 8:00 |

---

## 6. Pasos de implementación

1. Copiar `presentacion/plantilla_estilo_original.pptx` a `presentacion/ventas_joyeria_15min.pptx` y trabajar solo sobre la copia.

2. Hacer primero todo el trabajo estructural: duplicar (original 15 una vez, original 04 una vez, original 11 una vez), eliminar las originales 08, 09 y 13, y dejar el orden final de la sección 4 con el anexo al final.

3. Recién después editar los textos, reemplazando el contenido de cada corrida de texto sin tocar su formato.

4. Renumerar etiquetas de sección y números de pie de 01 a 14.

5. Verificar el contenido extrayendo el texto de las 17 láminas resultantes y comparándolo con la sección 4.

6. Verificar el aspecto renderizando a imagen y revisando cada lámina contra `presentacion/presentacion_original.pdf`.

7. Registrar la fase en `process/process.md` y hacer el commit con la nomenclatura de `AGENTS.md`.

### Limitaciones del entorno ya comprobadas

- En esta máquina no están instalados LibreOffice ni `pdftoppm`; sí están Microsoft PowerPoint y Keynote.

- `python-pptx` y `defusedxml` no están en `.venv`; instalarlos fuera del proyecto (sin tocar `requirements.txt`).

- Para renderizar un PDF a imágenes funcionó `pymupdf` instalado en un directorio temporal.

- `python-pptx` no duplica láminas: usar el script `add_slide.py` de la habilidad de PowerPoint o editar el XML desempaquetado.

- La extensión de Chrome no conectó en la sesión de planificación, por eso el entregable es un archivo y no una edición directa de Google Slides.

---

## 7. Criterios de finalización

- 14 láminas de contenido más 3 de anexo, en el orden de la sección 4.

- Todas las cifras coinciden con el notebook; ninguna se recalcula ni se redondea distinto de lo indicado aquí.

- Ningún texto desborda su caja ni se parte en dos líneas donde el original usaba una.

- Tipografías, colores, encabezado y pie idénticos al original.

- El archivo original y el Google Slides original quedan intactos.

- El nombre de la empresa no aparece en ningún texto (los datos están anonimizados).

---

## 8. Decisiones pendientes de Gerardo

| Tema | Valor asumido en este plan |
| :--- | :--- |
| Predicción de 2027 | No se incluye: el notebook solo contiene la proyección de 2025 contrastada con la venta real. |
| Reparto entre presentadores | Corte después de la lámina 07. |
| Anexo | Se conservan las tres láminas de proceso al final. |
