import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import numpy as np
import sqlite3
from pathlib import Path


def _build_violin_chart(
    df: pd.DataFrame,
    y_col: str,
    x_col: str | None = None,
    color_col: str | None = None,
    show_points: bool = False,
    show_box: bool = True,
    orientation: str = "v",
    split_by: str | None = None,
    show_mean: bool = True,
    show_median: bool = True,
):
    """
    Construye un gráfico de violín avanzado con estadísticas descriptivas
    """
    # Configuración de colores profesionales para aerolíneas
    color_map = {
        'satisfied': '#0a9396',
        'neutral or dissatisfied': '#ee9b00',
        'Business': '#005f73',
        'Eco': '#94d2bd',
        'Eco Plus': '#e9d8a6',
        'Male': '#457b9d',
        'Female': '#e63946',
        'Loyal Customer': '#2a9d8f',
        'disloyal Customer': '#f4a261',
        'Business travel': '#264653',
        'Personal Travel': '#e76f51'
    }
    
    fig = go.Figure()
    
    # Preparar datos según configuración
    if x_col and color_col and split_by:
        # Caso complejo: x, color y split
        groups = df.groupby([x_col, color_col])
    elif x_col and color_col:
        # x y color
        groups = df.groupby([x_col, color_col])
    elif x_col:
        # solo x
        groups = df.groupby(x_col)
    else:
        # sin agrupación
        groups = [(None, df)]
    
    # Generar violines
    for name, group_df in groups:
        if isinstance(name, tuple):
            legend_name = f"{name[0]} - {name[1]}" if len(name) > 1 else str(name[0])
            group_name = name[0] if x_col else None
            color_name = name[1] if len(name) > 1 else name[0]
        else:
            legend_name = str(name) if name else "Todos"
            group_name = name
            color_name = name
        
        # Obtener color
        trace_color = color_map.get(color_name, '#0a9396')
        
        # Calcular estadísticas
        data_values = group_df[y_col].dropna()
        if len(data_values) == 0:
            continue
            
        mean_val = data_values.mean()
        median_val = data_values.median()
        q1 = data_values.quantile(0.25)
        q3 = data_values.quantile(0.75)
        
        # Crear violín
        if orientation == "v":
            fig.add_trace(go.Violin(
                y=data_values,
                x=[group_name] * len(data_values) if group_name else None,
                name=legend_name,
                box_visible=show_box,
                meanline_visible=show_mean,
                points='all' if show_points else False,
                pointpos=-0.5 if show_points else 0,
                jitter=0.3 if show_points else 0,
                scalemode='width',
                width=0.6,
                line_color=trace_color,
                fillcolor=trace_color,
                opacity=0.7,
                hoveron="violins+points" if show_points else "violins",
                hovertemplate=(
                    f"<b>{legend_name}</b><br>"
                    f"{y_col}: %{{y:.2f}}<br>"
                    f"Media: {mean_val:.2f}<br>"
                    f"Mediana: {median_val:.2f}<br>"
                    f"Q1: {q1:.2f} | Q3: {q3:.2f}<br>"
                    "<extra></extra>"
                )
            ))
        else:
            fig.add_trace(go.Violin(
                x=data_values,
                y=[group_name] * len(data_values) if group_name else None,
                name=legend_name,
                box_visible=show_box,
                meanline_visible=show_mean,
                points='all' if show_points else False,
                pointpos=-0.5 if show_points else 0,
                jitter=0.3 if show_points else 0,
                scalemode='width',
                width=0.6,
                line_color=trace_color,
                fillcolor=trace_color,
                opacity=0.7,
                orientation='h',
                hoveron="violins+points" if show_points else "violins",
                hovertemplate=(
                    f"<b>{legend_name}</b><br>"
                    f"{y_col}: %{{x:.2f}}<br>"
                    f"Media: {mean_val:.2f}<br>"
                    f"Mediana: {median_val:.2f}<br>"
                    f"Q1: {q1:.2f} | Q3: {q3:.2f}<br>"
                    "<extra></extra>"
                )
            ))
    
    # Diseño profesional
    fig.update_layout(
        title=dict(
            text=f"Distribución de {y_col}" + (f" por {x_col}" if x_col else ""),
            x=0.5,
            xanchor='center',
            font=dict(size=20, color='#1e3a5f')
        ),
        xaxis_title=x_col if orientation == "v" else y_col,
        yaxis_title=y_col if orientation == "v" else x_col,
        template="plotly_white",
        hovermode='closest',
        showlegend=True if color_col else False,
        legend=dict(
            orientation="v",
            yanchor="top",
            y=0.99,
            xanchor="right",
            x=0.99,
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="#1e3a5f",
            borderwidth=1
        ),
        font=dict(size=12, family="Arial, sans-serif"),
        plot_bgcolor='rgba(248,249,250,0.8)',
        margin=dict(l=80, r=80, t=100, b=80),
        height=600
    )
    
    # Grid sutil
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(200,200,200,0.3)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(200,200,200,0.3)')
    
    return fig


def render(df: pd.DataFrame, key_prefix: str = "violin_") -> None:
    """
    Renderiza controles mejorados y gráfico de violín optimizado para datos de aerolíneas
    """
    st.subheader("📊 Análisis de Distribución con Gráfico de Violín")
    
    # Intentar cargar automáticamente la base 2 si existe
    try:
        base_dir = Path(__file__).resolve().parents[2]
        db2_path = base_dir / "data" / "processed" / "airline_passenger_satisfaction_2.db"
        if db2_path.exists():
            with sqlite3.connect(str(db2_path)) as conn:
                tables_df = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn)
                if not tables_df.empty:
                    if (tables_df['name'] == 'airline_passenger_satisfaction').any():
                        table_name = 'airline_passenger_satisfaction'
                    else:
                        table_name = tables_df['name'].iloc[0]
                    df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
    except Exception:
        pass
    
    # Identificar columnas numéricas y categóricas
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    categorical_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    
    # Columnas sugeridas específicas para el dataset
    service_cols = [c for c in numeric_cols if 'service' in c.lower() or 
                   'wifi' in c.lower() or 'food' in c.lower() or 
                   'comfort' in c.lower() or 'entertainment' in c.lower() or
                   'boarding' in c.lower() or 'cleanliness' in c.lower() or
                   'baggage' in c.lower() or 'checkin' in c.lower()]
    
    delay_cols = [c for c in numeric_cols if 'delay' in c.lower()]
    other_numeric = [c for c in numeric_cols if c not in service_cols and c not in delay_cols]

    # Fallbacks robustos para evitar selectores vacíos
    # Si alguna categoría está vacía, usar numeric_cols como respaldo
    if not service_cols:
        service_cols = numeric_cols[:]
    if not delay_cols:
        delay_cols = numeric_cols[:]
    if not other_numeric:
        other_numeric = numeric_cols[:]
    
    with st.sidebar:
        st.header("⚙️ Configuración del Violín")
        
        if not numeric_cols:
            st.error("No hay columnas numéricas en el dataset.")
            return
        
        # Sección de variable principal
        st.markdown("### 🎯 Variable a Analizar")
        
        # Selector con categorías
        col_category = st.radio(
            "Tipo de variable:",
            ["Servicios de Calificación", "Retrasos", "Otras Variables"],
            key=f"{key_prefix}cat"
        )
        
        options_map = {
            "Servicios de Calificación": service_cols,
            "Retrasos": delay_cols,
            "Otras Variables": other_numeric,
        }
        candidates = options_map.get(col_category, numeric_cols)
        if not candidates:
            candidates = numeric_cols
        y_col = st.selectbox("Variable numérica (Y)", options=candidates, key=f"{key_prefix}y")
        show_all = st.checkbox("Mostrar todos los violines (sin Passenger_ID)", value=False, key=f"{key_prefix}all")
        
        st.markdown("---")
        st.markdown("### 🎨 Agrupación y Segmentación")
        
        # Variables de agrupación
        x_options = ["(Ninguno)"] + (categorical_cols if categorical_cols else [])
        x_col = st.selectbox(
            "Eje X (agrupación primaria)",
            options=x_options,
            index=0,
            key=f"{key_prefix}x",
            help="Agrupa los violines en el eje X"
        )
        
        color_options = ["(Ninguno)"] + (categorical_cols if categorical_cols else [])
        color_col = st.selectbox(
            "Color (agrupación secundaria)",
            options=color_options,
            index=0,
            key=f"{key_prefix}color",
            help="Divide cada grupo por color"
        )
        
        st.markdown("---")
        st.markdown("### 🎛️ Opciones de Visualización")
        
        col1, col2 = st.columns(2)
        with col1:
            show_points = st.checkbox("Puntos", value=False, key=f"{key_prefix}points")
            show_mean = st.checkbox("Media", value=True, key=f"{key_prefix}mean")
        with col2:
            show_box = st.checkbox("Caja", value=True, key=f"{key_prefix}box")
            show_median = st.checkbox("Mediana", value=True, key=f"{key_prefix}median")
        
        orientation_choice = st.radio(
            "Orientación",
            options=["Vertical", "Horizontal"],
            horizontal=True,
            key=f"{key_prefix}orient"
        )
        orientation = "v" if orientation_choice == "Vertical" else "h"
        
        st.markdown("---")
        st.markdown("### 📊 Estadísticas Rápidas")
        
        # Mostrar estadísticas descriptivas
        if y_col:
            data_clean = df[y_col].dropna()
            if len(data_clean) > 0:
                st.metric("Media", f"{data_clean.mean():.2f}")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Mediana", f"{data_clean.median():.2f}")
                with col_b:
                    st.metric("Desv. Est.", f"{data_clean.std():.2f}")
                
                col_c, col_d = st.columns(2)
                with col_c:
                    st.metric("Mínimo", f"{data_clean.min():.2f}")
                with col_d:
                    st.metric("Máximo", f"{data_clean.max():.2f}")
    
    # Área principal: gráfico
    # Modo 'mostrar todos': un violín por variable numérica (excepto Passenger_ID)
    if 'show_all' in locals() and show_all:
        target_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c != 'Passenger_ID']
        for col in target_cols:
            try:
                df_clean_all = df.dropna(subset=[col])
                if len(df_clean_all) == 0:
                    continue
                fig_all = _build_violin_chart(
                    df=df_clean_all,
                    y_col=col,
                    x_col=None,
                    color_col=None,
                    show_points=False,
                    show_box=True,
                    orientation="v",
                    show_mean=True,
                    show_median=True
                )
                st.plotly_chart(fig_all, use_container_width=True)
            except Exception as e:
                st.warning(f"No se pudo renderizar {col}: {e}")
        return
    try:
        # Filtrar datos nulos
        df_clean = df.dropna(subset=[y_col])
        
        if len(df_clean) == 0:
            st.warning(f"No hay datos válidos para la variable '{y_col}'")
            return
        
        # Generar gráfico
        fig = _build_violin_chart(
            df=df_clean,
            y_col=y_col,
            x_col=None if x_col == "(Ninguno)" else x_col,
            color_col=None if color_col == "(Ninguno)" else color_col,
            show_points=show_points,
            show_box=show_box,
            orientation=orientation,
            show_mean=show_mean,
            show_median=show_median
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Insights automáticos
        st.markdown("---")
        st.markdown("### 💡 Insights Automáticos")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            skewness = df_clean[y_col].skew()
            st.metric(
                "Asimetría",
                f"{skewness:.2f}",
                help="Positivo: cola derecha | Negativo: cola izquierda"
            )
        
        with col2:
            cv = (df_clean[y_col].std() / df_clean[y_col].mean()) * 100
            st.metric(
                "Coef. Variación",
                f"{cv:.1f}%",
                help="Medida de dispersión relativa"
            )
        
        with col3:
            missing_pct = (df[y_col].isna().sum() / len(df)) * 100
            st.metric(
                "Datos Faltantes",
                f"{missing_pct:.1f}%",
                help="Porcentaje de valores nulos"
            )
        
        # Interpretación inteligente
        st.markdown("#### 🔍 Interpretación")
        
        if abs(skewness) < 0.5:
            dist_type = "simétrica (distribución normal aproximada)"
        elif skewness > 0:
            dist_type = "asimétrica positiva (cola larga hacia valores altos)"
        else:
            dist_type = "asimétrica negativa (cola larga hacia valores bajos)"
        
        st.info(f"La distribución de **{y_col}** es **{dist_type}**. "
                f"La variabilidad es {'alta' if cv > 30 else 'moderada' if cv > 15 else 'baja'} "
                f"(CV = {cv:.1f}%).")
        
    except Exception as e:
        st.error(f"Error al generar el gráfico de violín: {e}")
        st.exception(e)