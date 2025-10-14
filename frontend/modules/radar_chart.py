import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def _calculate_radar_metrics(df: pd.DataFrame, dims: list[str], group_col: str | None = None):
    """
    Calcula métricas estadísticas para el análisis del radar
    """
    metrics = {}
    
    if group_col and group_col in df.columns:
        for group_name, group_df in df.groupby(group_col, dropna=False):
            group_metrics = {}
            group_data = group_df[dims].dropna()
            
            if len(group_data) > 0:
                group_metrics['mean'] = group_data.mean().to_dict()
                group_metrics['std'] = group_data.std().to_dict()
                group_metrics['median'] = group_data.median().to_dict()
                group_metrics['cv'] = ((group_data.std() / group_data.mean()) * 100).to_dict()
                group_metrics['n_samples'] = len(group_data)
                
                # Área del polígono (proxy de performance general)
                values = group_data.mean().values
                group_metrics['area_score'] = np.mean(values)
                
                # Balance (desviación estándar de las dimensiones)
                group_metrics['balance_score'] = 1 - (np.std(values) / (np.mean(values) + 1e-6))
                
            metrics[str(group_name)] = group_metrics
    else:
        clean_data = df[dims].dropna()
        if len(clean_data) > 0:
            metrics['Global'] = {
                'mean': clean_data.mean().to_dict(),
                'std': clean_data.std().to_dict(),
                'median': clean_data.median().to_dict(),
                'cv': ((clean_data.std() / clean_data.mean()) * 100).to_dict(),
                'n_samples': len(clean_data),
                'area_score': np.mean(clean_data.mean().values),
                'balance_score': 1 - (np.std(clean_data.mean().values) / (np.mean(clean_data.mean().values) + 1e-6))
            }
    
    return metrics


def _build_radar_chart(
    df: pd.DataFrame,
    dims: list[str],
    group_col: str | None = None,
    normalize: bool = True,
    fill: str = 'toself',
    show_points: bool = True,
    opacity: float = 0.5,
) -> go.Figure:
    """
    Construye un gráfico de radar mejorado con múltiples grupos
    """
    if len(dims) < 3:
        raise ValueError("Se requieren al menos 3 dimensiones para un gráfico de radar")
    
    # Paleta de colores profesional
    color_palette = {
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
    
    default_colors = ['#0a9396', '#ee9b00', '#005f73', '#94d2bd', '#e9d8a6', '#ca6702']
    
    # Agregar por grupo o promedio global
    if group_col and group_col in df.columns:
        agg = df.groupby(group_col, dropna=False)[dims].mean().reset_index()
        groups = agg[group_col].astype(str).tolist()
    else:
        agg = pd.DataFrame([df[dims].mean().values], columns=dims)
        groups = ['Promedio Global']
    
    # Normalizar si es necesario
    plot_vals = agg[dims].copy()
    original_vals = plot_vals.copy()
    
    if normalize:
        mins = df[dims].min()
        maxs = df[dims].max()
        ranges = (maxs - mins).replace(0, 1)
        
        for dim in dims:
            if ranges[dim] > 0:
                plot_vals[dim] = (plot_vals[dim] - mins[dim]) / ranges[dim]
            else:
                plot_vals[dim] = 0.5
        
        plot_vals = plot_vals.fillna(0.5)
    
    # Crear gráfico
    fig = go.Figure()
    
    # Etiquetas de los ejes con saltos de línea para nombres largos
    theta_labels = [label.replace('_', ' ').title() if len(label) < 20 
                    else '<br>'.join([label[i:i+20] for i in range(0, len(label), 20)])
                    for label in dims]
    
    for i, row_idx in enumerate(plot_vals.index):
        group_name = groups[i]
        r_values = plot_vals.loc[row_idx].tolist()
        r_original = original_vals.loc[row_idx].tolist()
        
        # Cerrar el polígono
        r_closed = r_values + [r_values[0]]
        theta_closed = theta_labels + [theta_labels[0]]
        r_original_closed = r_original + [r_original[0]]
        
        # Seleccionar color
        color = color_palette.get(group_name, default_colors[i % len(default_colors)])
        
        # Crear texto hover personalizado
        hover_text = [
            f"<b>{theta_labels[j]}</b><br>" +
            f"Grupo: {group_name}<br>" +
            f"Valor: {r_original[j]:.2f}<br>" +
            (f"Normalizado: {r_values[j]:.2f}" if normalize else "")
            for j in range(len(theta_labels))
        ]
        hover_text.append(hover_text[0])  # Cerrar
        
        fig.add_trace(
            go.Scatterpolar(
                r=r_closed,
                theta=theta_closed,
                name=group_name,
                fill=fill,
                fillcolor=color if fill != 'none' else None,
                opacity=opacity if fill != 'none' else 1,
                mode='lines+markers' if show_points else 'lines',
                line=dict(color=color, width=2.5),
                marker=dict(size=8, color=color, line=dict(width=1, color='white')) if show_points else None,
                text=hover_text,
                hovertemplate='%{text}<extra></extra>',
            )
        )
    
    # Layout profesional
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1] if normalize else [df[dims].min().min(), df[dims].max().max()],
                showline=True,
                linewidth=2,
                linecolor='rgba(100,100,100,0.3)',
                gridcolor='rgba(150,150,150,0.2)',
                tickfont=dict(size=10),
            ),
            angularaxis=dict(
                linewidth=2,
                linecolor='rgba(100,100,100,0.3)',
                gridcolor='rgba(150,150,150,0.2)',
                tickfont=dict(size=11),
            ),
            bgcolor='rgba(248,249,250,0.5)'
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.1,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="#1e3a5f",
            borderwidth=1,
            font=dict(size=11)
        ),
        margin=dict(l=80, r=80, t=100, b=100),
        template="plotly_white",
        title=dict(
            text=f"Análisis Multidimensional" + (f" por {group_col}" if group_col else ""),
            x=0.5,
            xanchor='center',
            font=dict(size=18, color='#1e3a5f')
        ),
        height=650,
        hovermode='closest'
    )
    
    return fig


def _render_metrics_panel(metrics: dict, dims: list[str], normalize: bool):
    """
    Renderiza panel de métricas estadísticas
    """
    st.markdown("### 📊 Métricas de Performance")
    
    if not metrics:
        st.warning("No hay datos suficientes para calcular métricas")
        return
    
    # Crear tabs para cada grupo
    if len(metrics) > 1:
        tabs = st.tabs(list(metrics.keys()))
        for tab, (group_name, group_metrics) in zip(tabs, metrics.items()):
            with tab:
                _render_single_group_metrics(group_name, group_metrics, dims)
    else:
        group_name, group_metrics = list(metrics.items())[0]
        _render_single_group_metrics(group_name, group_metrics, dims)


def _render_single_group_metrics(group_name: str, group_metrics: dict, dims: list[str]):
    """
    Renderiza métricas para un solo grupo
    """
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "📈 Score General",
            f"{group_metrics.get('area_score', 0):.2f}",
            help="Promedio de todas las dimensiones"
        )
    
    with col2:
        balance = group_metrics.get('balance_score', 0)
        st.metric(
            "⚖️ Balance",
            f"{balance:.2%}",
            help="Qué tan equilibradas están las dimensiones (más alto = más equilibrado)"
        )
    
    with col3:
        st.metric(
            "📊 Muestras",
            f"{group_metrics.get('n_samples', 0):,}",
            help="Número de observaciones en este grupo"
        )
    
    # Tabla detallada por dimensión
    st.markdown("#### 🔍 Detalle por Dimensión")
    
    mean_dict = group_metrics.get('mean', {})
    std_dict = group_metrics.get('std', {})
    cv_dict = group_metrics.get('cv', {})
    
    detail_data = []
    for dim in dims:
        detail_data.append({
            'Dimensión': dim.replace('_', ' ').title(),
            'Media': f"{mean_dict.get(dim, 0):.2f}",
            'Desv. Est.': f"{std_dict.get(dim, 0):.2f}",
            'CV (%)': f"{cv_dict.get(dim, 0):.1f}",
        })
    
    df_detail = pd.DataFrame(detail_data)
    st.dataframe(df_detail, use_container_width=True, hide_index=True)
    
    # Identificar dimensiones fuertes y débiles
    if mean_dict:
        means_array = np.array([mean_dict.get(dim, 0) for dim in dims])
        max_idx = np.argmax(means_array)
        min_idx = np.argmin(means_array)
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.success(
                f"💪 **Dimensión Más Fuerte:**\n\n{dims[max_idx].replace('_', ' ').title()} ({means_array[max_idx]:.2f})"
            )
        with col_b:
            st.error(
                f"📉 **Dimensión Más Débil:**\n\n{dims[min_idx].replace('_', ' ').title()} ({means_array[min_idx]:.2f})"
            )

def render(df: pd.DataFrame, key_prefix: str = "radar_") -> None:
    """
    Renderiza gráfico de radar mejorado con métricas completas
    """
    st.subheader("🎯 Gráfico de Radar - Análisis Multidimensional")
    
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    categorical_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]

    # Detección de CSV de comparación de modelos y preselección de métricas
    model_metrics_cols = ["AUC", "Accuracy", "Precision", "Recall", "F1-Score"]
    has_model_radar_signature = all(col in df.columns for col in ["Model", *model_metrics_cols])
    
    # Identificar columnas de servicios automáticamente
    service_cols = [c for c in numeric_cols if 
                   'service' in c.lower() or 'wifi' in c.lower() or 
                   'food' in c.lower() or 'comfort' in c.lower() or 
                   'entertainment' in c.lower() or 'boarding' in c.lower() or 
                   'cleanliness' in c.lower() or 'baggage' in c.lower() or 
                   'checkin' in c.lower() or 'gate' in c.lower() or
                   'ease' in c.lower() or 'leg' in c.lower()]
    
    with st.sidebar:
        st.header("⚙️ Configuración del Radar")
        
        st.markdown("### 🎯 Dimensiones")
        
        # Opción de selección rápida
        quick_select = st.radio(
            "Selección rápida:",
            ["Personalizada", "Todos los Servicios", "Top 5 Servicios", "Top 3 + Retrasos"],
            key=f"{key_prefix}quick"
        )
        
        if has_model_radar_signature:
            # Preseleccionar métricas del CSV de modelos, en orden fijo
            default_dims = [c for c in model_metrics_cols if c in df.columns]
        else:
            if quick_select == "Todos los Servicios":
                default_dims = service_cols[:10] if len(service_cols) > 10 else service_cols
            elif quick_select == "Top 5 Servicios":
                default_dims = service_cols[:5] if len(service_cols) >= 5 else service_cols
            elif quick_select == "Top 3 + Retrasos":
                delay_cols = [c for c in numeric_cols if 'delay' in c.lower()]
                default_dims = (service_cols[:3] if len(service_cols) >= 3 else service_cols) + delay_cols[:2]
            else:
                default_dims = service_cols[:5] if len(service_cols) >= 5 else numeric_cols[:5]
        
        selected_dims = st.multiselect(
            "Selecciona dimensiones (≥3)",
            options=numeric_cols,
            default=default_dims,
            key=f"{key_prefix}dims",
            help="Elige al menos 3 variables numéricas para analizar"
        )
        
        st.markdown("---")
        st.markdown("### 🎨 Agrupación")
        
        group_options = ["(Ninguno)"] + categorical_cols
        group_default_index = 0
        if has_model_radar_signature and "Model" in categorical_cols:
            # Preseleccionar agrupación por modelo si está disponible
            group_default_index = group_options.index("Model") if "Model" in group_options else 0

        group_col = st.selectbox(
            "Agrupar por",
            options=group_options,
            index=group_default_index,
            key=f"{key_prefix}group_col",
            help="Compara diferentes grupos en el mismo radar"
        )
        
        # Filtro de grupos si hay muchos
        if group_col and group_col != "(Ninguno)":
            unique_groups = df[group_col].unique()
            if len(unique_groups) > 5:
                selected_groups = st.multiselect(
                    f"Filtrar grupos de {group_col}",
                    options=unique_groups,
                    default=list(unique_groups[:3]),
                    key=f"{key_prefix}filter_groups"
                )
                if selected_groups:
                    df = df[df[group_col].isin(selected_groups)]
        
        st.markdown("---")
        st.markdown("### 🎛️ Visualización")
        
        normalize = st.checkbox(
            "Normalizar ejes (0-1)",
            value=True,
            key=f"{key_prefix}normalize",
            help="Escala todas las dimensiones al rango 0-1"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            show_points = st.checkbox(
                "Mostrar puntos",
                value=True,
                key=f"{key_prefix}show_points"
            )
        with col2:
            fill_area = st.checkbox(
                "Rellenar área",
                value=True,
                key=f"{key_prefix}fill_area"
            )
        
        opacity = st.slider(
            "Opacidad del relleno",
            min_value=0.1,
            max_value=1.0,
            value=0.5,
            step=0.1,
            key=f"{key_prefix}opacity"
        )
    
    # Validación
    if len(selected_dims) < 3:
        st.warning("⚠️ Selecciona al menos 3 dimensiones para visualizar el radar.")
        return
    
    # Generar gráfico y métricas
    try:
        # Calcular métricas
        metrics = _calculate_radar_metrics(
            df=df,
            dims=selected_dims,
            group_col=None if group_col == "(Ninguno)" else group_col
        )
        
        # Generar gráfico
        fig = _build_radar_chart(
            df=df,
            dims=selected_dims,
            group_col=None if group_col == "(Ninguno)" else group_col,
            normalize=normalize,
            show_points=show_points,
            fill="toself" if fill_area else "none",
            opacity=opacity
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Panel de métricas
        st.markdown("---")
        _render_metrics_panel(metrics, selected_dims, normalize)
        
        # Insights adicionales
        st.markdown("---")
        st.markdown("### 💡 Insights Clave")
        
        if len(metrics) > 1:
            # Comparación entre grupos
            scores = {name: m['area_score'] for name, m in metrics.items()}
            best_group = max(scores, key=scores.get)
            worst_group = min(scores, key=scores.get)
            
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"🏆 **Mejor Performance:** {best_group} ({scores[best_group]:.2f})")
            with col2:
                st.warning(f"📊 **Menor Performance:** {worst_group} ({scores[worst_group]:.2f})")
        else:
            # Análisis individual
            group_name, group_data = list(metrics.items())[0]
            balance = group_data['balance_score']
            
            if balance > 0.8:
                st.success("✅ Las dimensiones están muy equilibradas")
            elif balance > 0.6:
                st.info("ℹ️ Las dimensiones tienen balance moderado")
            else:
                st.warning("⚠️ Hay desbalance significativo entre dimensiones")
        
    except Exception as e:
        st.error(f"❌ Error al generar el radar: {e}")
        st.exception(e)