import pandas as pd
import plotly.express as px
import streamlit as st

def _build_violin_chart(
    df: pd.DataFrame,
    y_col: str,
    x_col: str | None = None,
    color_col: str | None = None,
    show_points: bool = True,
    show_box:  bool = True,
    orientation: str = "v",
):
    fig = px.violin(
        df,
        y=y_col if orientation == "v" else None,
        x=x_col if orientation == "v" else y_col,
        color=color_col,
        points="all" if show_points else False,
        box=show_box,
    )
    fig.update_layout(
        margin=dict(l=10, r=10, t=40, b=40),
        template="plotly"
    )
    return fig

def render(df: pd.DataFrame, key_prefix: str = "violin_") -> None:
    """
    Renderiza los controles en la barra lateral y el gráfico de violín en el área principal.
    Pasa un DataFrame ya cargado (idealmente desde app.py)
    """
    st.subheader("Gráfico de Violín")
    
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    categorical_col = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    
    with st.sidebar:
        st.header("Parámetros del Violín")
        if not numeric_cols:
            st.error("Mo hay columnas numéricas en el dataset.")
            return
        y_col = st.selectbox("Variable numérica (Y)", options=numeric_cols, key=f"{key_prefix}y")
        x_col = st.selectbox("Eje X (categórico, opcional)", options=["(Ninguno)"] + categorical_col, index=0, key=f"{key_prefix}x")
        color_col = st.selectbox("Color (categórico, opcional)", options=["(Ninguno)"] + categorical_col, index=0, key=f"{key_prefix}color")
        show_points = st.checkbox("Mostrar puntos individuales", value=False, key=f"{key_prefix}points")
        show_box = st.checkbox("Mostrar caja (box) dentro del violín", value=True, key=f"{key_prefix}box")
        orientation_choice = st.radio("Orientación", options=["Vertical", "Horizontal"], horizontal=True, key=f"{key_prefix}orient")
        orientation = "v" if orientation_choice == "Vertical" else "h"
        
    try:
        fig = _build_violin_chart(
            df=df,
            y_col=y_col,
            x_col=None if x_col == "(Ninguno)" else x_col,
            color_col=None if x_col == "(Ninguno)" else color_col,
            show_points=show_points,
            orientation=orientation,
        )
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"No se pudo generar el violín: {e}")