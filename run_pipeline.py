"""
Orquestador del pipeline completo del proyecto VAB Flower Chart (Argentina 2024).
1. Extract: lectura del Excel de CEPAL (52 ramas, 24 jurisdicciones)
2. Transform: agregación a 8 macro-sectores y cálculo de participaciones
3. Load: protocolo de validación contable y exportación del CSV analítico
4. Viz: lámina editorial en PNG y SVG a partir del CSV analítico
"""

import sys
import time
from pathlib import Path

# Asegurar importación del paquete src
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.etl.extract import extract_raw_vab_data
from src.etl.transform import transform_vab_data
from src.etl.load import load_vab_data
from src.viz.plot import load_processed_data, create_vab_flower_chart
from src.config import OUTPUT_PNG_PATH, OUTPUT_SVG_PATH

def run_full_pipeline():
    start_time = time.time()
    print("=" * 65)
    print(" PIPELINE INICIADO: VAB FLOWER CHART (ARGENTINA 2024)")
    print("=" * 65)
    
    # PASO 1: EXTRACCIÓN
    print("\n[Paso 1/4] Extrayendo datos desde Excel...")
    raw_data = extract_raw_vab_data()
    
    # PASO 2: TRANSFORMACIÓN
    print("\n[Paso 2/4] Agregando a 8 macro-sectores y calculando participaciones...")
    df_prov, df_tidy = transform_vab_data(raw_data)
    
    # PASO 3: CARGA (validación + exportación del CSV)
    print("\n[Paso 3/4] Validando y exportando el dataset analítico...")
    csv_path = load_vab_data(raw_data, df_prov, df_tidy)
    
    # PASO 4: VISUALIZACIÓN (lee el CSV recién exportado)
    print("\n[Paso 4/4] Renderizando visualización preliminar (PNG 300 DPI y SVG)...")
    create_vab_flower_chart(*load_processed_data(csv_path))
    
    elapsed = time.time() - start_time
    print("=" * 65)
    print(f" PIPELINE COMPLETADO CON ÉXITO EN {elapsed:.2f} SEGUNDOS")
    print(f" • Datos analíticos: {csv_path}")
    print(f" • Gráfico PNG:      {OUTPUT_PNG_PATH}")
    print(f" • Gráfico SVG:      {OUTPUT_SVG_PATH}")
    print("=" * 65)

if __name__ == "__main__":
    run_full_pipeline()
