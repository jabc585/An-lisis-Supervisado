import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

def _build_radar_chart(
    df: pd.DataFrame,
    dims: list[str],
    group_col: str | None = None,
    normalize: bool = True,
    fill: str = 'toself',
    show_points: bool = True,
) -> go.Figure:
    if len(dims) < 3:
        raise ValueError("Se requieren al menos 3 dimensiones para un gráfico de radar")
    
    # Agregar por grupo o promedio global
    if group_col and group_col in df.columns:
        agg = df.groupby(group_col, dropna=False)[dims].mean().reset_index()
        groups = agg[group_col].astype(str).tolist()
    else:
        agg = pd.DataFrame([df[dims].mean().values], columns=dims)
        groups = ['Promedio']
        
    plot_vals = agg.copy()
    if normalize:
        mins = df[dims].min()
        maxs = df[dims].max()
        ranges = (maxs - mins).replace(0, 1)  # Evitar división por cero
        norm = (plot_vals[dims] - mins) / ranges
        norm = norm.fillna(0.5)  # Manejar NaNs
        plot_vals[dims] = norm
        
    theta = dims
    fig = go.Figure()
    for i, row in plot_vals.iterrows():
        r = row[dims].tolist()
        # Cerrar el polígono
        r_closed = r + [r[0]]
        theta_closed = theta + [theta[0]]
        fig.add_trace(
            go.Scatterpolar(
                r=r_closed,
                theta=theta_closed,
                name=str(groups[i]),
                fill=fill,
                mode='lines+markers' if show_points else 'lines',
                marker=dict(size=8) if show_points else None,
            )
        )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1] if normalize else None)),
        legend=dict(orientation="h", yanchor="bottom", y=-0.1),
        margin=dict(l=40, r=40, t=40, b=40),
        template="plotly"
    )
    return fig

def render(df: pd.DataFrame, key_prefix: str = "radar_") -> None:
    """
    Renderiza los controles en la barra lateral y el gráfico de radar en el área principal.
    Pasa un DataFrame ya cargado (idealmente desde app.py).
    """
    st.subheader("📊 Gráfico de Radar")
    
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    categorical_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    
    with st.sidebar:
        st.header("Configuración del Gráfico de Radar")
        selected_dims = st.multiselect(
            "Columnas numéricas (>=3) para los ejes",
            options=numeric_cols,
            default=[c for c in numeric_cols[:4]],
            key=f"{key_prefix}dims",
        )
        group_col = st.selectbox(
            "Columna categórica para agrupar (opcional)",
            options=[None] + categorical_cols,
            index=0,
            key=f"{key_prefix}group_col",
        )
        normalize = st.checkbox(
            "Normalizar ejes (0 a 1)", value=True, key=f"{key_prefix}normalize"
        )
        show_points = st.checkbox(
            "Mostrar puntos en los vértices", value=True, key=f"{key_prefix}show_points"
        )
        fill_area = st.selectbox(
            "Rellenar área", value=True, key=f"{key_prefix}fill_area"
        )
        
    if len(selected_dims) < 3:
        st.warning("⚠️ Selecciona al menos 3 columnas numéricas para mostrar el gráfico de radar.")
        return
    
    try:
        fig = _build_radar_chart(
            df=df,
            dims=selected_dims,
            group_col=None if group_col == "(Ninguno)" else group_col,
            normalize=normalize,
            show_points=show_points,
            fill="toself" if fill_area else "none",
        )
        st.ploty.chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"No se pudo generar el radar: {e}")