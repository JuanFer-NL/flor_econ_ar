"""
Módulo de geometría floral para visualización inspirada en el OECD Better Life Index.
Dibuja pétalos mediante curvas de Bézier cúbicas con transformaciones afines isotrópicas.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.path import Path
from matplotlib.transforms import Affine2D
from typing import List, Tuple

def make_teardrop_petal_path(length: float, width_ratio: float = 0.38) -> Path:
    """
    Genera un trazado paramétrico de pétalo tipo lágrima / gota suave.
    length: longitud del pétalo desde la base hasta la punta.
    width_ratio: esbeltez del pétalo (ancho máximo relativo a la longitud).
    """
    w = length * width_ratio
    verts = [
        (0.0, 0.0),                  # Vértice base
        (-w * 0.45, length * 0.35),  # Punto de control 1 (flanco izquierdo)
        (-w * 0.70, length * 0.85),  # Punto de control 2 (cúpula izquierda redondeada)
        (0.0, length),               # Punta del pétalo
        (w * 0.70, length * 0.85),   # Punto de control 3 (cúpula derecha redondeada)
        (w * 0.45, length * 0.35),   # Punto de control 4 (flanco derecho)
        (0.0, 0.0),                  # Retorno a base
    ]
    codes = [
        Path.MOVETO,
        Path.CURVE4,
        Path.CURVE4,
        Path.CURVE4,
        Path.CURVE4,
        Path.CURVE4,
        Path.CURVE4,
    ]
    return Path(verts, codes)

def petal_length(pct: float, reference_max_share: float, max_petal_length: float) -> float:
    """
    Largo del pétalo con escala de raíz cuadrada: como el ancho es proporcional al largo,
    el ÁREA del pétalo (lo que el ojo compara) resulta proporcional a la participación.
    """
    return np.sqrt(min(pct / reference_max_share, 1.0)) * max_petal_length


def draw_single_flower(
    ax, 
    cx: float, 
    cy: float, 
    stem_height: float, 
    sector_shares_pct: List[float], 
    colors: List[str],
    max_petal_length: float = 0.85,
    reference_max_share: float = 50.0,
    zorder_base: int = 3,
    ghost_shares_pct: List[float] = None,
    ghost_min_change: float = 0.0
) -> None:
    """
    Renderiza una flor completa con tallo y 8 pétalos orientados angularmente.
    
    Parámetros:
    - ax: Eje de Matplotlib.
    - cx, cy: Coordenadas del vértice superior del tallo (centro de la flor).
    - stem_height: Altura del tallo desde y=0 hasta cy.
    - sector_shares_pct: Lista de participaciones porcentuales (0 a 100) de los 8 sectores.
    - colors: Colores correspondientes a cada sector.
    - max_petal_length: Longitud máxima en unidades del gráfico para el sector de mayor peso.
    - reference_max_share: Porcentaje de referencia que alcanza max_petal_length.
    - ghost_shares_pct: Participaciones de un año base (p. ej. 2004), dibujadas como contorno punteado.
    - ghost_min_change: Cambio mínimo (puntos porcentuales) para dibujar el contorno de un sector.
    """
    # 1. Tallo vertical
    # Para flores normales (cy == stem_height), nace en el suelo y=0.
    # Para flores flotantes (como la guía de anatomía), nace en cy - stem_height dentro de su caja.
    y_base_stem = max(0.0, cy - stem_height)
    ax.plot(
        [cx, cx], [y_base_stem, cy], 
        color="#64748B", 
        lw=2.2, 
        zorder=zorder_base, 
        solid_capstyle="round"
    )
    # Punto de contacto en la base del tallo
    ax.scatter(cx, y_base_stem, color="#64748B", s=28, zorder=zorder_base + 1)
    
    # 2. Renderizado de los 8 pétalos
    n_petals = len(sector_shares_pct)
    assert n_petals == 8, f"Se esperaban 8 sectores, se recibieron {n_petals}"
    
    for i, (pct, col) in enumerate(zip(sector_shares_pct, colors)):
        if pct <= 0.2:  # Omitir si la participación es casi nula para limpieza visual
            continue
            
        p_len = petal_length(pct, reference_max_share, max_petal_length)

        petal_path = make_teardrop_petal_path(p_len, width_ratio=0.38)
        
        # Ángulo de rotación horario (Clockwise): pétalo 0 (Norte/12h), 1 (1:30h), ..., 7 (10:30h)
        # Coincide con el orden de lectura y la leyenda (1 a 8)
        angle_deg = -i * (360.0 / n_petals)
        
        transform = Affine2D().rotate_deg(angle_deg).translate(cx, cy) + ax.transData
        
        patch = mpatches.PathPatch(
            petal_path,
            transform=transform,
            facecolor=col,
            edgecolor="white",
            linewidth=0.9,
            alpha=0.92,
            zorder=zorder_base + 2
        )
        ax.add_patch(patch)
        
    # 3. Flor fantasma del año base: solo contorno, por encima del relleno.
    # Se dibuja solo en los sectores que cambiaron al menos `ghost_min_change` puntos,
    # para que lo visible sea lo que importa.
    if ghost_shares_pct is not None:
        for i, (pct, pct_now) in enumerate(zip(ghost_shares_pct, sector_shares_pct)):
            if pct <= 0.2 or abs(pct - pct_now) < ghost_min_change:
                continue
            p_len = petal_length(pct, reference_max_share, max_petal_length)
            transform = Affine2D().rotate_deg(-i * (360.0 / n_petals)).translate(cx, cy) + ax.transData
            ax.add_patch(mpatches.PathPatch(
                make_teardrop_petal_path(p_len, width_ratio=0.38),
                transform=transform,
                facecolor="none",
                edgecolor="#0F172A",
                linewidth=1.15,
                linestyle=(0, (2.2, 1.3)),
                alpha=0.95,
                zorder=zorder_base + 2.5
            ))

    # 4. Punto de unión (nodo de inserción en el tallo)
    junction = plt.Circle((cx, cy), 0.035, facecolor="#1E293B", edgecolor="white", lw=0.8, zorder=zorder_base + 3)
    ax.add_patch(junction)
