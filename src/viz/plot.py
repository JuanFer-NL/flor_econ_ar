"""
Módulo principal de visualización editorial (Camino C: Data Journalism).
Compone el gráfico panorámico 16:9 con las 24 provincias agrupadas por región,
guía anatómica de lectura, anotaciones económicas y exportación a PNG y SVG.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
from typing import Dict, Any, List

from src.config import (
    SECTORES, REGIONES, PROCESSED_DATA_PATH, FONTS_DIR,
    OUTPUT_PNG_PATH, OUTPUT_SVG_PATH
)
from src.viz.flower import draw_single_flower, petal_length

# Escala de los pétalos (raíz cuadrada: área proporcional a la participación)
PETAL_MAX_LEN = 0.78      # Largo (unidades del gráfico) de un sector con PETAL_REF_SHARE
PETAL_REF_SHARE = 60.0    # Cubre la mayor participación sectorial de la serie (57,5%)
GHOST_MIN_CHANGE = 5.0    # Puntos de cambio 2004→2024 para dibujar el contorno fantasma


# Tipografía editorial: Source Sans 3, incluida en assets/fonts para que el gráfico
# se vea igual en cualquier máquina (licencia SIL Open Font License)
from pathlib import Path
from matplotlib import font_manager

for font_file in FONTS_DIR.glob("*.ttf"):
    font_manager.fontManager.addfont(str(font_file))
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Source Sans 3", "Segoe UI", "Arial", "DejaVu Sans"]


def es(value: float, decimals: int = 1) -> str:
    """Formatea un número con coma decimal (convención argentina)."""
    return f"{value:.{decimals}f}".replace(".", ",")

PROV_COLUMNS = [
    "order_idx", "province_name", "province_code", "region",
    "prov_share_nat_pct", "prov_share_nat_pct_2004",
]

def load_processed_data(csv_path: Path = PROCESSED_DATA_PATH) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Lee el CSV analítico del pipeline ETL (formato largo provincia x sector) y
    reconstruye el resumen por provincia que necesita el gráfico.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"No se encontró el CSV del pipeline en {csv_path}. "
            "Ejecutá primero run_pipeline.py."
        )
    df_tidy = pd.read_csv(csv_path, encoding="utf-8")
    df_tidy = df_tidy.sort_values(["order_idx", "sector_id"]).reset_index(drop=True)
    df_prov = (
        df_tidy[PROV_COLUMNS]
        .drop_duplicates("province_code")
        .sort_values("order_idx")
        .reset_index(drop=True)
    )
    print(f"[VIZ] Datos leídos desde: {csv_path} ({len(df_prov)} provincias, {len(df_tidy)} registros)")
    return df_prov, df_tidy

def create_vab_flower_chart(df_prov: pd.DataFrame, df_tidy: pd.DataFrame) -> None:
    """
    Construye la lámina editorial completa con las 24 jurisdicciones.
    """
    print("[VIZ] Iniciando renderizado del gráfico editorial panorámico...")
    
    # 1. Configuración de dimensiones y lienzo (16:9 panorámico)
    fig_w, fig_h = 24.0, 13.5
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=300)
    bg_color = "#FAF8F5"  # Tono papel editorial cálido
    fig.patch.set_facecolor(bg_color)
    
    # Eje principal para el gráfico
    # [left, bottom, width, height]
    ax = fig.add_axes([0.05, 0.05, 0.92, 0.74])
    ax.set_facecolor(bg_color)
    ax.set_aspect("equal")
    
    # Parámetros de escala vertical (tallo)
    h_base = 0.0        # El suelo ES el 0%: el tallo codifica la participación sin offset
    scale_y = 0.31      # Factor de escala por punto porcentual de VAB nacional
    lbl_dy = -0.45      # Desplazamiento de las etiquetas bajo el suelo (deja lugar a los pétalos)
    
    def calc_stem_height(pct_nat: float) -> float:
        return h_base + scale_y * pct_nat
        
    # 2. Asignación de posiciones horizontales (X) agrupadas por región
    provinces_pos = []
    current_x = 1.1
    intra_spacing = 1.05  # Espacio entre provincias de una misma región
    inter_gap = 0.85      # Espacio extra entre regiones distintas
    
    region_spans = {}     # Para dibujar corchetes/rótulos regionales
    
    # Preparar lookup de participaciones por provincia
    # {prov_name: [pct_sec_1, pct_sec_2, ..., pct_sec_8]}
    prov_shares_lookup = {}
    prov_shares_lookup_2004 = {}
    for prov_name, group in df_tidy.groupby("province_name"):
        sorted_group = group.sort_values("sector_id")
        prov_shares_lookup[prov_name] = sorted_group["sector_share_prov_pct"].tolist()
        prov_shares_lookup_2004[prov_name] = sorted_group["sector_share_prov_pct_2004"].tolist()
        
    prov_row_lookup = {r["province_name"]: r for _, r in df_prov.iterrows()}
    
    colors_8 = [s["color"] for s in SECTORES]
    
    for reg_idx, (reg_name, reg_info) in enumerate(REGIONES.items()):
        start_x = current_x
        for prov_item in reg_info["provincias"]:
            p_name = prov_item["name"]
            p_meta = prov_row_lookup.get(p_name)
            if p_meta is None:
                continue
                
            pct_nat = p_meta["prov_share_nat_pct"]
            stem_h = calc_stem_height(pct_nat)
            shares = prov_shares_lookup.get(p_name, [0.0]*8)
            
            provinces_pos.append({
                "x": current_x,
                "stem_h": stem_h,
                "pct_nat": pct_nat,
                "shares": shares,
                "shares_2004": prov_shares_lookup_2004.get(p_name),
                "stem_h_2004": calc_stem_height(p_meta["prov_share_nat_pct_2004"]),
                "name": p_name,
                "code": prov_item["code"],
                "region": reg_name,
                "sheet": prov_item["sheet"]
            })
            current_x += intra_spacing
            
        end_x = current_x - intra_spacing
        region_spans[reg_name] = {
            "start": start_x,
            "end": end_x,
            "center": (start_x + end_x) / 2.0,
            "color": reg_info["color"]
        }
        current_x += inter_gap  # Salto inter-regional
        
    total_x_max = current_x
    
    # 3. Línea de suelo (Baseline)
    ax.axhline(0, color="#64748B", lw=1.8, zorder=2)
    
    # 4. Renderizado de las 24 flores y etiquetas
    for p in provinces_pos:
        # Dibujar flor
        draw_single_flower(
            ax=ax,
            cx=p["x"],
            cy=p["stem_h"],
            stem_height=p["stem_h"],
            sector_shares_pct=p["shares"],
            colors=colors_8,
            max_petal_length=PETAL_MAX_LEN,
            reference_max_share=PETAL_REF_SHARE,
            zorder_base=3,
            ghost_shares_pct=p["shares_2004"],
            ghost_min_change=GHOST_MIN_CHANGE
        )
        # Marca horizontal en el tallo: altura que tenía la provincia en 2004
        ax.plot(
            [p["x"] - 0.11, p["x"] + 0.11], [p["stem_h_2004"]] * 2,
            color="#1E293B", lw=1.6, solid_capstyle="butt", zorder=4
        )
        
        # 1. Porcentaje VAB nacional justo al pie del tallo (azul destacado)
        ax.text(
            p["x"], -0.22 + lbl_dy, f"{es(p['pct_nat'])}%",
            ha="center", va="top",
            fontsize=9.5, fontweight="bold",
            color="#2563EB"
        )
        
        # 2. Nombre completo en horizontal; los nombres compuestos se parten en dos líneas
        two_line_names = {
            "Buenos Aires": "Buenos\nAires",
            "Ciudad de Buenos Aires": "CABA",
            "Ciudad de Bs. As.": "CABA",
            "Santiago del Estero": "Santiago\ndel Estero",
            "Sgo. del Estero": "Santiago\ndel Estero",
            "Tierra del Fuego": "Tierra\ndel Fuego",
            "T. del Fuego": "Tierra\ndel Fuego",
            "Entre Ríos": "Entre\nRíos",
            "La Pampa": "La\nPampa",
            "San Juan": "San\nJuan",
            "San Luis": "San\nLuis",
            "La Rioja": "La\nRioja",
            "Río Negro": "Río\nNegro",
            "Santa Cruz": "Santa\nCruz",
            "Santa Fe": "Santa\nFe",
        }
        display_name = two_line_names.get(p["name"], p["name"])

        ax.text(
            p["x"], -0.55 + lbl_dy, display_name,
            ha="center", va="top", ma="center",
            fontsize=9.5, fontweight="semibold",
            color="#1E293B", linespacing=1.05
        )
        
    # 5. Rótulos y divisores regionales
    for reg_name, span in region_spans.items():
        # Fondo sutil tipo 'badge' para agrupar visualmente la región
        rect = mpatches.FancyBboxPatch(
            (span["start"] - 0.45, -2.15 + lbl_dy),
            (span["end"] - span["start"] + 0.90),
            0.30,
            boxstyle="round,pad=0.08",
            facecolor="#E2E8F0",
            edgecolor="none",
            alpha=0.85,
            zorder=1
        )
        ax.add_patch(rect)
        
        ax.text(
            span["center"], -2.00 + lbl_dy, 
            f"REGIÓN {reg_name.upper()}",
            ha="center", va="center",
            fontsize=9.5, fontweight="bold",
            color="#1E293B"
        )
        
        # Línea divisoria vertical tenue entre regiones (excepto la última)
        if span["end"] < total_x_max - inter_gap - 1.0:
            sep_x = span["end"] + inter_gap / 2.0
            ax.axvline(sep_x, color="#CBD5E1", linestyle=":", lw=1.2, zorder=0)

    # 6. Eje Y y líneas de referencia horizontales (Grid)
    y_ticks_pcts = [0, 5, 10, 15, 20, 25, 30]
    y_ticks_pos = [calc_stem_height(pct) for pct in y_ticks_pcts]
    
    for pct, y_pos in zip(y_ticks_pcts, y_ticks_pos):
        ax.axhline(y_pos, color="#E2E8F0", linestyle="--", lw=1.0, zorder=0, alpha=0.85)
        # Etiqueta en el eje izquierdo
        ax.text(
            -0.3, y_pos, f"{pct}%",
            ha="right", va="center",
            fontsize=10.5, fontweight="600",
            color="#64748B"
        )
        
    # Título del eje sobre la columna de etiquetas, para dejar libre la banda de Buenos Aires + CABA
    ax.text(
        -0.3, calc_stem_height(30) + 0.55,
        "% del VAB\nnacional",
        ha="right", va="bottom", ma="right",
        fontsize=10.0, fontweight="bold",
        color="#334155"
    )

    # 7. Guía de lectura ("ANATOMÍA DE LA FLOR")
    # Ubicada arriba de NOA/NEA en una zona despejada
    guide_cx, guide_cy = 13.2, 10.1
    guide_shares = [25.0] * 8
    draw_single_flower(
        ax=ax,
        cx=guide_cx,
        cy=guide_cy,
        stem_height=2.3,
        sector_shares_pct=guide_shares,
        colors=colors_8,
        max_petal_length=0.66,
        reference_max_share=40.0,
        zorder_base=5,
        # Ejemplo: dos sectores que cambiaron (uno creció y otro se achicó) y el resto sin contorno
        ghost_shares_pct=[25.0, 38.0, 25.0, 25.0, 25.0, 25.0, 25.0, 12.0],
        ghost_min_change=GHOST_MIN_CHANGE
    )
    ax.plot(
        [guide_cx - 0.11, guide_cx + 0.11], [guide_cy - 1.95] * 2,
        color="#1E293B", lw=1.6, solid_capstyle="butt", zorder=6
    )
    
    # Caja explicativa de la guía (dimensiones proporcionadas con margen holgado)
    guide_box = mpatches.FancyBboxPatch(
        (guide_cx - 2.8, guide_cy - 4.75),
        8.5, 5.95,
        boxstyle="round,pad=0.25",
        facecolor="#FFFFFF",
        edgecolor="#CBD5E1",
        lw=1.0,
        alpha=0.96,
        zorder=4
    )
    ax.add_patch(guide_box)
    
    # Anotaciones con flechas en la guía
    # Flecha 1: apunta a la punta del pétalo superior (Agro, 0°)
    ax.annotate(
        "Tamaño del pétalo:\nPeso del sector en el\nproducto provincial (%)",
        xy=(guide_cx, guide_cy + 0.52),
        xytext=(guide_cx + 1.25, guide_cy + 0.30),
        fontsize=9.5,
        color="#334155",
        fontweight="500",
        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.12", color="#64748B", lw=1.1),
        zorder=7
    )
    # Flecha 2: apunta al centro del tallo visible debajo de los pétalos
    ax.annotate(
        "Altura del tallo:\nAporte de la provincia al\nVAB nacional total (%)",
        xy=(guide_cx, guide_cy - 1.25),
        xytext=(guide_cx + 1.25, guide_cy - 1.30),
        fontsize=9.5,
        color="#334155",
        fontweight="500",
        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.10", color="#64748B", lw=1.1),
        zorder=7
    )

    # Flecha 3: comparación con el año base 2004 (contorno punteado + marca en el tallo)
    ax.annotate(
        f"Marca en el tallo y contorno punteado: 2004\n"
        f"(contorno solo si el sector cambió {GHOST_MIN_CHANGE:.0f}+ puntos)",
        xy=(guide_cx + 0.12, guide_cy - 1.95),
        xytext=(guide_cx + 1.25, guide_cy - 2.25),
        fontsize=9.5,
        color="#334155",
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.10", color="#64748B", lw=1.1),
        zorder=7
    )

    # 8. Anotaciones de periodismo de datos (Callouts narrativos)
    # Callout 1: Neuquén y Vaca Muerta (apunta exactamente a la punta del pétalo rojo en Patagonia)
    # Valores del sector Minería (id 2) en 2004 y 2024, calculados desde los datos
    def sector_row(code: str, sector_id: int) -> pd.Series:
        return df_tidy[(df_tidy["province_code"] == code) & (df_tidy["sector_id"] == sector_id)].iloc[0]

    def mining(code: str) -> pd.Series:
        return sector_row(code, 2)

    def petal_tip(pos: Dict[str, Any], sector_id: int, share: float) -> tuple:
        """Coordenadas de la punta de un pétalo (sentido horario desde el norte)."""
        length = petal_length(share, PETAL_REF_SHARE, PETAL_MAX_LEN)
        theta = np.deg2rad((sector_id - 1) * 45.0)
        return (pos["x"] + length * np.sin(theta), pos["stem_h"] + length * np.cos(theta))

    # Estilos de callout: neutro para todos; bordó (color de Minería) solo para las historias mineras
    callout_neutral = dict(
        fontsize=9.5, color="#1E293B", zorder=7,
        bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec="#94A3B8", lw=0.9, alpha=0.96),
    )
    callout_mining = dict(
        callout_neutral,
        bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec=SECTORES[1]["color"], lw=1.1, alpha=0.96),
    )
    arrow_neutral = dict(arrowstyle="->", color="#475569", lw=1.2)
    arrow_mining = dict(arrowstyle="->", color=SECTORES[1]["color"], lw=1.3)

    nqn_pos = next(p for p in provinces_pos if p["code"] == "NQN")
    nqn_min = mining("NQN")
    ax.annotate(
        f"Vaca Muerta: el VAB minero se multiplicó ×{es(nqn_min['sector_vab_m'] / nqn_min['sector_vab_m_2004'])}\n"
        f"y Neuquén pasó del {es(nqn_min['prov_share_nat_pct_2004'])}% al {es(nqn_min['prov_share_nat_pct'])}% del país.\n"
        f"La minería sigue explicando el {nqn_min['sector_share_prov_pct']:.0f}% local",
        xy=petal_tip(nqn_pos, 2, nqn_min["sector_share_prov_pct"]),
        xytext=(nqn_pos["x"] - 0.5, nqn_pos["stem_h"] + 2.8),
        arrowprops=dict(arrow_mining, connectionstyle="arc3,rad=-0.15"),
        gid="callout_neuquen", **callout_mining
    )
    
    # Callout 1b: Catamarca, la flor marchita (apunta a la punta del pétalo fantasma minero de 2004)
    cat_pos = next(p for p in provinces_pos if p["code"] == "CAT")
    cat_min = mining("CAT")
    ax.annotate(
        f"Flor marchita: tras el fin de la explotación de Bajo de la\n"
        f"Alumbrera (2018), la minería pasó del {cat_min['sector_share_prov_pct_2004']:.0f}% al "
        f"{cat_min['sector_share_prov_pct']:.0f}% del VAB\nde Catamarca (su VAB minero real cayó un "
        f"{(1 - cat_min['sector_vab_m'] / cat_min['sector_vab_m_2004']) * 100:.0f}%)",
        # Apunta a la punta del pétalo fantasma minero de 2004
        xy=petal_tip(cat_pos, 2, cat_min["sector_share_prov_pct_2004"]),
        xytext=(cat_pos["x"] - 2.6, cat_pos["stem_h"] + 2.6),
        arrowprops=dict(arrow_mining, connectionstyle="arc3,rad=-0.2"),
        gid="callout_catamarca", **callout_mining
    )

    # Callout 2: Buenos Aires y concentración (apunta al pétalo fabril azul a 90° Este)
    bue_pos = next(p for p in provinces_pos if p["code"] == "BUE")
    ax.annotate(
        f"Buenos Aires concentra el {es(bue_pos['pct_nat'])}% del VAB\n"
        f"nacional; la industria explica el {sector_row('BUE', 3)['sector_share_prov_pct']:.0f}% local",
        xy=petal_tip(bue_pos, 3, sector_row("BUE", 3)["sector_share_prov_pct"]),
        xytext=(bue_pos["x"] + 2.4, bue_pos["stem_h"] + 0.65),
        arrowprops=dict(arrow_neutral, connectionstyle="arc3,rad=-0.12"),
        gid="callout_buenos_aires", **callout_neutral
    )
    
    # Callout 3: CABA y servicios (apunta con flecha nítida a la flor terciaria de CABA)
    caba_pos = next(p for p in provinces_pos if p["code"] == "CABA")
    ax.annotate(
        f"CABA, perfil terciario: finanzas e inmobiliarias\n"
        f"explican el {sector_row('CABA', 7)['sector_share_prov_pct']:.0f}% del VAB porteño",
        # Apunta al centro de la flor (el pétalo de Finanzas mira al oeste, hacia Buenos Aires)
        xy=(caba_pos["x"] + 0.12, caba_pos["stem_h"] + 0.12),
        xytext=(caba_pos["x"] + 1.9, caba_pos["stem_h"] + 1.25),
        arrowprops=dict(arrow_neutral, connectionstyle="arc3,rad=-0.15"),
        gid="callout_caba", **callout_neutral
    )

    # Callout 4: Santa Fe y agroindustria (apunta a la punta del pétalo verde agropecuario)
    sfe_pos = next(p for p in provinces_pos if p["code"] == "SFE")
    ax.annotate(
        f"Santa Fe, corazón agroindustrial: agro\n"
        f"({es(sector_row('SFE', 1)['sector_share_prov_pct'])}%) e industria ({es(sector_row('SFE', 3)['sector_share_prov_pct'])}%)",
        xy=petal_tip(sfe_pos, 1, sector_row("SFE", 1)["sector_share_prov_pct"]),
        xytext=(sfe_pos["x"] + 1.6, sfe_pos["stem_h"] + 1.65),
        arrowprops=dict(arrow_neutral, connectionstyle="arc3,rad=0.12"),
        gid="callout_santa_fe", **callout_neutral
    )

    # 8b. Banda del hallazgo principal: Buenos Aires + CABA = la mitad del VAB nacional
    df_amba = df_prov[df_prov["province_code"].isin(["BUE", "CABA"])]
    amba_2024 = df_amba["prov_share_nat_pct"].sum()
    amba_2004 = df_amba["prov_share_nat_pct_2004"].sum()
    band_top = 12.55
    band = mpatches.FancyBboxPatch(
        (bue_pos["x"] - 0.47, 0.0),
        caba_pos["x"] - bue_pos["x"] + 0.94,
        band_top,
        boxstyle="round,pad=0,rounding_size=0.12",
        facecolor="#DBEAFE", edgecolor="none", alpha=0.55, zorder=0.5, gid="banda_amba"
    )
    ax.add_patch(band)
    band_cx = (bue_pos["x"] + caba_pos["x"]) / 2.0
    ax.text(
        band_cx, band_top - 0.12, f"{es(amba_2024)}%",
        ha="center", va="top", fontsize=17, fontweight="bold", color="#1E3A8A",
        zorder=6, gid="banda_amba_valor"
    )
    ax.text(
        band_cx, band_top - 0.66, f"del VAB nacional\n({es(amba_2004)}% en 2004)",
        ha="center", va="top", fontsize=9.5, color="#1E3A8A", linespacing=1.15,
        zorder=6, gid="banda_amba_texto"
    )

    # Ajuste de límites del eje
    ax.set_xlim(-0.8, total_x_max + 0.5)
    ax.set_ylim(-2.45 + lbl_dy, band_top + 0.1)
    
    # Ocultar espinas (spines) y ticks estándar
    for s in ["top", "right", "bottom", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(left=False, labelleft=False, bottom=False, labelbottom=False)

    # 9. Leyenda de los 8 sectores, integrada en la guía de lectura (debajo de la flor de ejemplo)
    legend_patches = [
        mpatches.Patch(facecolor=s["color"], edgecolor="white", label=f"{s['id']}. {s['name']}")
        for s in SECTORES
    ]
    leg = ax.legend(
        handles=legend_patches,
        ncol=2,
        loc="upper center",
        bbox_to_anchor=(guide_cx + 1.0, guide_cy - 2.55),
        bbox_transform=ax.transData,
        frameon=False,
        fontsize=10.0,
        title="PÉTALOS: 8 MACRO-SECTORES",
        title_fontsize=10.0,
        handlelength=1.4,
        columnspacing=1.2,
        labelspacing=0.45
    )
    leg.set_zorder(8)
    leg.get_title().set_fontweight("bold")
    leg.get_title().set_color("#0F172A")

    # 10. Cabecera editorial (Header)
    fig.text(
        0.05, 0.880,
        "La Flor de la Economía Argentina",
        fontsize=34.0, fontweight="bold", color="#0F172A", gid="titulo"
    )

    # 11. Pie de página (Footer)
    fig.text(
        0.05, 0.008, 
        "Fuente: elaboración propia con datos de CEPAL (2022), «Desagregación provincial del valor agregado bruto de la Argentina, base 2004» "
        "(LC/TS.2022/196), en colaboración con el Ministerio de Economía y CEP XXI. cepal.org/es/publicaciones/47900\n"
        "VAB a precios básicos, en millones de pesos a precios constantes de 2004; 2024 con datos preliminares.\n"
        "Agrupamiento en 8 macro-sectores según CIIU Rev. 3.1.",
        fontsize=9.5, color="#64748B", linespacing=1.3, gid="fuente"
    )
    fig.text(
        0.965, 0.008,
        "JuMar · Concurso 'Contar con Datos'",
        ha="right", fontsize=10.0, fontweight="bold", color="#475569", gid="firma"
    )

    # SVG para la edición final en Inkscape: el texto queda como texto editable
    # (no como trazos) y cada elemento clave lleva un id reconocible (gid)
    plt.rcParams["svg.fonttype"] = "none"

    # Guardar en alta resolución
    plt.savefig(OUTPUT_PNG_PATH, dpi=300, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.savefig(OUTPUT_SVG_PATH, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close()
    
    print(f"[VIZ] ✓ Imagen PNG generada: {OUTPUT_PNG_PATH}")
    print(f"[VIZ] ✓ Vectorial SVG generado: {OUTPUT_SVG_PATH}")

if __name__ == "__main__":
    df_p, df_t = load_processed_data()
    create_vab_flower_chart(df_p, df_t)
