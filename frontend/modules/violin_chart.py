import pandas as pd
import plotly.express as px
import streamlit as st
import seaborn as sns
import matplotlib.pyplot as plt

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
        use_matplotlib = st.checkbox("Usar estilo Seaborn/Matplotlib", value=True, help="Gráfico tipo seaborn.violinplot con hue y split si aplica", key=f"{key_prefix}mpl")
        
    try:
        if use_matplotlib:
            # Estilo Seaborn, similar al ejemplo solicitado
            plt.figure(figsize=(8, 5))
            plot_df = df.copy()
            x_sel = None if x_col == "(Ninguno)" else x_col
            hue_sel = None if color_col == "(Ninguno)" else color_col
            split_ok = False
            if hue_sel and x_sel:
                # split=True solo si hue tiene exactamente 2 categorías
                try:
                    n_unique = plot_df[hue_sel].nunique(dropna=True)
                    split_ok = (n_unique == 2)
                except Exception:
                    split_ok = False
            # Orientación
            orient = 'v' if orientation == 'v' else 'h'
            sns.violinplot(
                data=plot_df,
                x=x_sel if orient == 'v' else None,
                y=y_col if orient == 'v' else None,
                hue=hue_sel,
                split=split_ok,
                orient=orient,
                inner='box' if show_box else 'quartile',
                cut=0
            )
            if orient == 'v':
                plt.title(f"Distribución de {y_col}" + (f" por {x_sel}" if x_sel else "") + (f" y {hue_sel}" if hue_sel else ""))
                plt.xlabel(x_sel if x_sel else "")
                plt.ylabel(y_col)
            else:
                plt.title(f"Distribución de {y_col}" + (f" por {x_sel}" if x_sel else "") + (f" y {hue_sel}" if hue_sel else ""))
                plt.xlabel(y_col)
                plt.ylabel(x_sel if x_sel else "")
            plt.tight_layout()
            st.pyplot(plt.gcf(), clear_figure=True)
        else:
            fig = _build_violin_chart(
                df=df,
                y_col=y_col,
                x_col=None if x_col == "(Ninguno)" else x_col,
                color_col=None if color_col == "(Ninguno)" else color_col,
                show_points=show_points,
                orientation=orientation,
            )
            st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"No se pudo generar el violín: {e}")