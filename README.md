# La Flor de la Economía Argentina (VAB provincial, 2004–2024)
**Análisis Territorial de la Estructura Productiva y Disparidad Regional**  
*Proyecto para el Concurso "Contar con Datos"*

![La Flor de la Economía Argentina](La%20Flor%20de%20la%20Economía%20Argentina%20-%20Contar%20con%20Datos%20-%20JuMar.png)

---

## 1. Qué muestra el gráfico

Para este proyecto nos inspiramos en el *Better Life Index* (BLI) de la OCDE, diseñado originalmente por Moritz Stefaner y Jerome Cukier. Tomamos la idea de las flores y la adaptamos para mostrar la matriz productiva de las 24 jurisdicciones de Argentina en 2024, comparada con la que tenían en 2004.

Lo que encontramos es que Buenos Aires y CABA generan el 51,7% del VAB nacional en 2024, prácticamente lo mismo que en 2004 (52,8%). Es decir, en dos décadas la concentración territorial casi no se movió. Los cambios se dieron en los márgenes, como ser el caso de Neuquén, que creció con Vaca Muerta y pasó del 3,2% al 4,4% del país, o el de Catamarca, que perdió su minería (pasó del 43% al 10% de su economía).

El trabajo combina lo que aporta la Economía (Cuentas Nacionales y Desarrollo Regional) con herramientas de Ingeniería de Datos y Periodismo de Datos (*Data Journalism*).

### Cómo se lee la flor
* **Tallo:** su altura es la participación de la provincia en el VAB nacional total (%). Con solo mirar los tallos ya se puede ver lo concentrada que está la economía del país.
* **Pétalos:** cada uno de los 8 pétalos es un macro-sector económico.
  * **Color:** identifica la rama de actividad.
  * **Tamaño:** muestra cuánto pesa ese sector dentro del producto provincial (%). El largo se calcula con la raíz cuadrada de la participación, esto debido a que lo que el ojo compara es el área del pétalo, y de esta forma el área queda proporcional al porcentaje.
* **Comparación con 2004:**
  * **Contorno punteado:** son los pétalos de 2004 dibujados sobre la flor de 2024, solo en los sectores que cambiaron 5 puntos porcentuales o más (30 casos en 15 provincias). Si el contorno sobresale del pétalo coloreado, el sector pesaba más en 2004. Si queda adentro, ganó peso.
  * **Marca horizontal en el tallo:** indica la altura (participación en el VAB nacional) que tenía la provincia en 2004.

---

## 2. Fuente y metodología

**Fuente:** CEPAL (2022). *Desagregación provincial del valor agregado bruto de la Argentina, base 2004* (LC/TS.2022/196). Documentos de Proyectos, Comisión Económica para América Latina y el Caribe, elaborado en colaboración con el Ministerio de Economía de la Argentina y el Centro de Estudios para la Producción (CEP XXI). Los datos abiertos están disponibles en [cepal.org/es/publicaciones/47900](https://www.cepal.org/es/publicaciones/47900-desagregacion-provincial-valor-agregado-bruto-la-argentina-base-2004) (anexo Excel `Jurisdiccion_52sectores.xlsx`).

Los valores están a precios básicos, en millones de pesos a precios constantes de 2004. De toda la serie usamos dos cortes, 2004 (el año base) y 2024, que tiene valores preliminares.

**Aclaración sobre los precios constantes:** como las participaciones (de cada provincia en el total nacional y de cada sector en la economía provincial) se calculan a precios de 2004, lo que reflejan son cambios en el volumen de producción y no en los precios relativos. Si se midiesen a precios corrientes, las participaciones de 2024 podrían ser distintas, sobre todo en sectores cuyos precios evolucionaron muy diferente del promedio, como la minería y los hidrocarburos. No podemos cuantificar esa diferencia con esta fuente, ya que el dataset publicado solo trae la serie a precios constantes.

### Los 8 macro-sectores

El dataset original viene desagregado en 52 ramas de actividad, demasiadas para mostrarlas en una flor. Por eso las agrupamos en 8 macro-sectores, siguiendo la Clasificación Industrial Internacional Uniforme (CIIU Rev. 3.1).

| # | Macro-Sector | Color (`sector_color`) | Ramas CIIU Originales (Filas Excel) |
|---|:---|:---:|:---|
| 1 | Agropecuario y Pesca | `#16A34A` | Fila 7 (Agro y ganadería), Fila 8 (Silvicultura), Fila 9 (Pesca). |
| 2 | Minería, Petróleo y Gas | `#7F1D1D` | Fila 10 (Petróleo, gas, carbón), Fila 11 (Minerales y canteras). |
| 3 | Industria Manufacturera | `#1D4ED8` | Filas 12 a 35 (24 ramas: alimentos, químicos, automotriz, etc.). |
| 4 | Construcción y Serv. Públicos | `#C2410C` | Filas 36-38 (Electricidad, gas, agua) y Fila 39 (Construcción). |
| 5 | Comercio, Hoteles y Rest. | `#EAB308` | Fila 40 (Comercio), Filas 41-42 (Hotelería y gastronomía). |
| 6 | Transporte y Comunicaciones | `#A78BFA` | Fila 43 (Transporte), Fila 44 (Comunicaciones). |
| 7 | Finanzas e Inmobiliarias | `#2DD4BF` | Filas 45-47 (Finanzas, seguros), Filas 48-49 (Inmobiliarias/alquiler). |
| 8 | Serv. Sociales y Adm. Pública | `#BE185D` | Fila 50 (Adm. pública), 51-54 (Educación/Salud), 55-58 (Comunitarios/doméstico). |

El detalle fila por fila está en [`data/metadata/mapping_52_to_8.csv`](data/metadata/mapping_52_to_8.csv).

---

## 3. Agrupamiento territorial

Las 24 jurisdicciones están agrupadas por región geográfica (columna `region` del CSV), para poder comparar tanto dentro de cada región como entre ellas.

1. **Región Pampeana (6):** Buenos Aires, Ciudad de Bs. As. (CABA), Córdoba, Santa Fe, Entre Ríos, La Pampa.
2. **Región Cuyo (3):** Mendoza, San Juan, San Luis.
3. **Región NOA (6):** Tucumán, Salta, Santiago del Estero, Jujuy, Catamarca, La Rioja.
4. **Región NEA (4):** Chaco, Misiones, Corrientes, Formosa.
5. **Región Patagonia (5):** Neuquén, Chubut, Río Negro, Santa Cruz, Tierra del Fuego.

---

## 4. Estructura del proyecto

El proyecto tiene dos partes. Por un lado está el ETL, que toma el Excel y genera un CSV analítico, y por otro lado la visualización, que lee ese CSV y genera el gráfico en PNG y SVG. El CSV es lo único que conecta a una con la otra.

El gráfico que sale de Python es una versión preliminar. A partir de ese SVG hicimos la edición final en Inkscape, en la que pulimos el diseño y agregamos elementos como el encabezado, el recuadro de "Datos Rápidos" y los detalles decorativos. La visualización final es la que se ve al comienzo de este README, y su archivo editable es [`outputs/figures/grafico_vab_2004-2024_final.svg`](outputs/figures/grafico_vab_2004-2024_final.svg).

```
├── data/
│   ├── raw/                           # Archivos originales inmutables (Excel y PDF metodológico)
│   │   ├── Jurisdiccion_52sectores.xlsx
│   │   └── S2200369_es.pdf
│   ├── metadata/
│   │   └── mapping_52_to_8.csv        # Diccionario de equivalencias 52 -> 8 sectores
│   └── processed/
│       └── vab_2024_analitico.csv     # Dataset analítico (tidy): salida del ETL, entrada del gráfico
├── assets/
│   └── fonts/                         # Source Sans 3, Source Serif 4 + licencias OFL
├── src/
│   ├── config.py                      # Taxonomía sectorial, paleta, rutas y regiones
│   ├── etl/
│   │   ├── extract.py                 # Extracción de 2004 y 2024 (columnas localizadas por año)
│   │   ├── transform.py               # Agregación sectorial y participaciones (2024 y columnas _2004)
│   │   ├── validate.py                # Protocolo de QA (aserciones contables, balance de sumas = 100%)
│   │   └── load.py                    # Valida y exporta el CSV analítico
│   └── viz/
│       ├── flower.py                  # Geometría de pétalos (Bézier) y flor fantasma de 2004
│       └── plot.py                    # Lectura del CSV y composición editorial
├── outputs/
│   └── figures/
│       ├── grafico_vab_2024.png       # Versión preliminar en mapa de bits (300 DPI)
│       ├── grafico_vab_2024.svg       # Versión preliminar vectorial, base de la edición en Inkscape
│       └── grafico_vab_2004-2024_final.svg  # Visualización final editable (Inkscape)
├── La Flor de la Economía Argentina - Contar con Datos - JuMar.png  # Visualización final (300 ppp)
├── requirements.txt                   # Dependencias de Python con versiones fijas
└── run_pipeline.py                    # Pipeline completo: extract -> transform -> load -> viz
```

### El CSV analítico (`vab_2024_analitico.csv`)

Está en formato largo, con 192 filas (24 provincias × 8 sectores), codificación UTF-8 y separado por comas. Estas son sus columnas:

| Columna | Descripción |
|---|---|
| `order_idx` | Orden de la provincia (por región y VAB 2024) |
| `province_name`, `province_code`, `region` | Identificación de la jurisdicción |
| `sector_id`, `sector_name`, `sector_short`, `sector_color` | Macro-sector (1 a 8) |
| `sector_vab_m`, `sector_vab_m_2004` | VAB del sector en la provincia (M$ constantes de 2004) |
| `sector_share_prov_pct`, `sector_share_prov_pct_2004` | Peso del sector en la economía provincial (%) |
| `prov_share_nat_pct`, `prov_share_nat_pct_2004` | Peso de la provincia en el VAB nacional (%, repetido por sector) |

---

## 5. Control de calidad de los datos

Antes de guardar el CSV, la etapa *load* (`src/etl/load.py`) ejecuta las pruebas de `src/etl/validate.py`. Si alguna falla, el archivo no se escribe.

1. **Cardinalidad:** tienen que estar las 24 jurisdicciones y los 8 sectores (24 × 8 = 192 registros).
2. **Completitud y no negatividad:** no puede haber valores nulos (`NaN`) ni negativos.
3. **Cierre sectorial:** las participaciones de los 8 sectores tienen que sumar 100% en cada una de las 24 provincias (con una tolerancia de ±0,05 puntos porcentuales).
4. **Consistencia cruzada:** el total de cada hoja provincial tiene que coincidir con el que figura en la matriz consolidada `VABpb`. Además, las 24 provincias tienen que aparecer en dicha matriz. Si falta alguna la prueba falla, en lugar de pasarla por alto.
5. **Balance nacional:** la suma de las 24 provincias más el sector *No Distribuido* tiene que dar el Total Nacional.

Las pruebas 2 a 5 se aplican tanto a 2024 como a 2004, ya que la comparación entre ambos años solo tiene sentido si los dos están verificados con el mismo criterio. El balance nacional queda de la siguiente forma (en millones de pesos de 2004):

| Año | Suma de las 24 provincias | No Distribuido | Total Nacional |
|---|---:|---:|---:|
| 2004 | 412.133,35 | 294,11 | 412.427,46 |
| 2024 | 586.860,62 | 354,44 | 587.215,05 |

---

## 6. Cómo reproducir el proyecto

Se necesita Python 3.12. Las dependencias están en [`requirements.txt`](requirements.txt).

Primero hay que crear el entorno virtual e instalar las dependencias (solo la primera vez):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Después se ejecuta el pipeline completo:

```bash
.venv/bin/python run_pipeline.py
```

En Windows hay que reemplazar `.venv/bin/` por `.venv\Scripts\`.

### Archivos que genera
* **Datos:** [`data/processed/vab_2024_analitico.csv`](data/processed/vab_2024_analitico.csv)
* **Gráfico preliminar en alta resolución:** [`outputs/figures/grafico_vab_2024.png`](outputs/figures/grafico_vab_2024.png)
* **Gráfico preliminar vectorial (para editar en Inkscape, Figma o Illustrator):** [`outputs/figures/grafico_vab_2024.svg`](outputs/figures/grafico_vab_2024.svg)

**Aclaración:** cada ejecución sobrescribe estos archivos, pero no la [visualización final](La%20Flor%20de%20la%20Economía%20Argentina%20-%20Contar%20con%20Datos%20-%20JuMar.png), que se editó a mano, ni su SVG editable. Si editás el SVG en Inkscape, guardalo con otro nombre.

---

## 7. Tipografías

El gráfico preliminar usa Source Sans 3 (Adobe), que está incluida en [`assets/fonts/`](assets/fonts/) y se carga desde `src/viz/plot.py`, por lo que se ve igual en cualquier máquina sin tener que instalar nada. Si la carpeta no está disponible, se usa Segoe UI o Arial como respaldo.

En la visualización final, que se editó en Inkscape, el título está en Source Serif 4 (Adobe), también incluida en la carpeta (versión variable, redonda e itálica). Los demás textos están en Segoe UI, la tipografía de Windows.

**Aclaración:** el SVG final pide primero Source Sans 3 y, si no está instalada en el sistema, usa Segoe UI. Para volver a exportarlo igual a la imagen final hay que tener instaladas Source Serif 4 y Segoe UI, pero no Source Sans 3. Segoe UI es de Microsoft y no tiene licencia libre, por lo que no la incluimos en el repositorio.

Las dos que sí están incluidas se distribuyen bajo la SIL Open Font License 1.1.

| Tipografía | Licencia | Fuente |
|---|---|---|
| Source Sans 3 (versión 3.052R) | [`OFL.txt`](assets/fonts/OFL.txt) | [adobe-fonts/source-sans](https://github.com/adobe-fonts/source-sans) |
| Source Serif 4 | [`OFL-SourceSerif4.txt`](assets/fonts/OFL-SourceSerif4.txt) | [google/fonts](https://github.com/google/fonts/tree/main/ofl/sourceserif4) (proyecto original [adobe-fonts/source-serif](https://github.com/adobe-fonts/source-serif)) |
