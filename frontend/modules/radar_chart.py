import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from typing import List, Optional
from plotly.colors import hex_to_rgb
import matplotlib.pyplot as plt

class RadarChartManager:
    """Gestor optimizado para gráficos de radar"""
    
    def __init__(self):
        self.default_metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'AUC']
    
    def _validate_data(self, df: pd.DataFrame, dimensions: List[str]) -> bool:
        """Valida que los datos sean adecuados para el radar"""
        if len(dimensions) < 3:
            st.warning("⚠️ Se requieren al menos 3 dimensiones para el radar")
            return False
        
        missing_dims = [dim for dim in dimensions if dim not in df.columns]
        if missing_dims:
            st.error(f"❌ Dimensiones faltantes: {missing_dims}")
            return False
        
        # Verificar que haya datos numéricos
        numeric_check = df[dimensions].apply(pd.to_numeric, errors='coerce').notna().all().all()
        if not numeric_check:
            st.error("❌ Las dimensiones seleccionadas deben ser numéricas")
            return False
        
        return True
    
    def _normalize_data(self, df: pd.DataFrame, dimensions: List[str]) -> pd.DataFrame:
        """Normaliza datos para escala 0-1"""
        normalized = df[dimensions].copy()
        
        for dim in dimensions:
            min_val = normalized[dim].min()
            max_val = normalized[dim].max()
            range_val = max_val - min_val
            
            if range_val > 0:
                normalized[dim] = (normalized[dim] - min_val) / range_val
            else:
                normalized[dim] = 0.5  # Valor medio para constantes
        
        return normalized
    
    def build_radar_chart(
        self,
        df: pd.DataFrame,
        dimensions: List[str],
        group_column: Optional[str] = None,
        normalize: bool = True,
        show_points: bool = True,
        fill_area: bool = True
    ) -> go.Figure:
        """Construye gráfico de radar optimizado con Plotly"""
        
        if not self._validate_data(df, dimensions):
            return go.Figure()
        
        # Preparar datos
        if group_column and group_column in df.columns:
            # Agrupar por categoría
            grouped_data = df.groupby(group_column)[dimensions].mean().reset_index()
            groups = grouped_data[group_column].astype(str).tolist()
            plot_data = grouped_data
        else:
            # Promedio global
            avg_values = df[dimensions].mean().to_frame().T
            plot_data = avg_values
            groups = ['Promedio Global']
        
        # Normalizar si es necesario
        if normalize:
            plot_data[dimensions] = self._normalize_data(plot_data, dimensions)
        
        # Crear figura
        fig = go.Figure()
        
        # Colores para diferentes grupos
        colors = px.colors.qualitative.Plotly
        
        for i, (idx, row) in enumerate(plot_data.iterrows()):
            values = row[dimensions].tolist()
            values += values[:1]  # Cerrar el polígono
            
            # Ángulos para cada dimensión
            angles = np.linspace(0, 2 * np.pi, len(dimensions), endpoint=False).tolist()
            angles += angles[:1]
            
            # Nombre del grupo
            group_name = groups[i] if group_column else 'Promedio'
            # Color y relleno
            color = colors[i % len(colors)]
            rgba_fill = None
            if fill_area:
                rgb = hex_to_rgb(color)
                rgba_fill = f"rgba({rgb[0]},{rgb[1]},{rgb[2]},0.2)"
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=angles,
                name=group_name,
                fill='toself' if fill_area else 'none',
                fillcolor=rgba_fill,
                line=dict(color=color, width=2),
                marker=dict(
                    size=6 if show_points else 0,
                    color=color
                ),
                hovertemplate=(
                    f"<b>{group_name}</b><br>" +
                    "<br>".join([f"{dim}: %{{r:.3f}}" for dim in dimensions]) +
                    "<extra></extra>"
                )
            ))
        
        # Configurar layout
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1] if normalize else None,
                    tickvals=[0, 0.25, 0.5, 0.75, 1] if normalize else None,
                    ticktext=['0', '0.25', '0.5', '0.75', '1'] if normalize else None,
                    gridcolor='lightgray',
                    linecolor='gray'
                ),
                angularaxis=dict(
                    tickmode='array',
                    tickvals=angles[:-1],
                    ticktext=dimensions,
                    gridcolor='lightgray',
                    linecolor='gray',
                    rotation=90
                ),
                bgcolor='rgba(0,0,0,0.02)'
            ),
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.15,
                xanchor="center",
                x=0.5
            ),
            margin=dict(l=50, r=50, t=50, b=80),
            height=500,
            template="plotly_white"
        )
        
        return fig
    
    def render(self, df: pd.DataFrame, key_prefix: str = "radar_"):
        """Interfaz principal optimizada para Streamlit"""
        st.header("📊 Gráfico de Radar Interactivo")
        
        # Sidebar optimizado
        with st.sidebar:
            st.header("⚙️ Configuración del Radar")
            
            # Selección de dimensiones con sugerencias inteligentes
            numeric_cols = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
            categorical_cols = [col for col in df.columns if not pd.api.types.is_numeric_dtype(df[col])]
            
            if not numeric_cols:
                st.error("❌ No hay columnas numéricas en el dataset")
                return
            
            # Dimensiones sugeridas (métricas comunes primero)
            suggested_dims = [col for col in self.default_metrics if col in numeric_cols]
            other_dims = [col for col in numeric_cols if col not in suggested_dims]
            all_dims = suggested_dims + other_dims
            
            selected_dims = st.multiselect(
                "📏 Dimensiones para el radar (mínimo 3):",
                options=all_dims,
                default=suggested_dims[:min(5, len(suggested_dims))],
                help="Selecciona métricas numéricas para comparar",
                key=f"{key_prefix}dims"
            )
            
            # Grupo opcional
            group_col = st.selectbox(
                "🎨 Agrupar por categoría:",
                options=["(Ninguno)"] + categorical_cols,
                index=0,
                help="Divide el radar por categorías",
                key=f"{key_prefix}group"
            )
            
            # Opciones de visualización en expander
            with st.expander("🎛️ Opciones Avanzadas"):
                col1, col2 = st.columns(2)
                
                with col1:
                    normalize = st.checkbox(
                        "Normalizar escala",
                        value=True,
                        help="Escala todas las métricas de 0 a 1",
                        key=f"{key_prefix}norm"
                    )
                    show_points = st.checkbox(
                        "Mostrar puntos",
                        value=True,
                        help="Muestra puntos en los vértices",
                        key=f"{key_prefix}points"
                    )
                
                with col2:
                    fill_area = st.checkbox(
                        "Rellenar áreas", 
                        value=True,
                        help="Rellena las áreas del radar",
                        key=f"{key_prefix}fill"
                    )
                    show_stats = st.checkbox(
                        "Mostrar estadísticas",
                        value=True,
                        help="Métricas estadísticas básicas",
                        key=f"{key_prefix}stats"
                    )
            # Opción de estilo Matplotlib (similar al ejemplo solicitado)
            use_matplotlib = st.checkbox(
                "Usar estilo Matplotlib (simple)",
                value=True,
                help="Dibuja un radar simple con líneas y relleno por modelo",
                key=f"{key_prefix}mpl"
            )
            # Selector de modelos (si existe columna 'Model')
            if 'Model' in df.columns:
                model_options = df['Model'].astype(str).tolist()
                selected_models = st.multiselect(
                    "Modelos a mostrar:",
                    options=model_options,
                    default=model_options,
                    key=f"{key_prefix}models"
                )
            else:
                selected_models = None
        
        # Validación mínima de dimensiones
        if len(selected_dims) < 3:
            st.warning("""
            ⚠️ **Selecciona al menos 3 dimensiones**  
            El gráfico de radar necesita múltiples métricas para crear la forma poligonal.
            """)
            
            # Sugerencia automática
            if len(numeric_cols) >= 3:
                st.info(f"💡 **Sugerencias:** {', '.join(numeric_cols[:4])}")
            return
        
        try:
            if use_matplotlib and selected_dims:
                # Estilo Matplotlib como el ejemplo proporcionado
                metrics = selected_dims
                # Filtrar modelos si corresponde
                plot_df = df.copy()
                if selected_models is not None:
                    plot_df = plot_df[plot_df['Model'].astype(str).isin(selected_models)]
                # Preparar valores
                values = plot_df[metrics].to_numpy(dtype=float)
                labels = plot_df['Model'].astype(str).tolist() if 'Model' in plot_df.columns else [f"Serie {i+1}" for i in range(len(values))]
                N = len(metrics)
                angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
                angles += angles[:1]
                plt.figure(figsize=(8, 8))
                ax = plt.subplot(111, polar=True)
                plt.xticks(angles[:-1], metrics, color='grey', size=10)
                # Escala radial automática según datos (sin normalizar), similar al ejemplo
                for i, label in enumerate(labels):
                    vals = values[i].tolist()
                    vals += vals[:1]
                    ax.plot(angles, vals, linewidth=2, label=label)
                    ax.fill(angles, vals, alpha=0.15)
                plt.title("Comparación de Modelos - Radar Chart", size=15, y=1.1)
                plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
                st.pyplot(plt.gcf(), clear_figure=True)
                # Estadísticas opcionales
                if show_stats:
                    self._show_statistics(df, metrics, group_col)
            else:
                # Plotly (interactivo)
                fig = self.build_radar_chart(
                    df=df,
                    dimensions=selected_dims,
                    group_column=None if group_col == "(Ninguno)" else group_col,
                    normalize=normalize,
                    show_points=show_points,
                    fill_area=fill_area
                )
                st.plotly_chart(fig, use_container_width=True)
                if show_stats:
                    self._show_statistics(df, selected_dims, group_col)
        except Exception as e:
            st.error(f"❌ Error generando radar: {str(e)}")
            st.info("💡 Verifica que los datos sean numéricos y tengan valores válidos")
    
    def _show_statistics(self, df: pd.DataFrame, dimensions: List[str], group_col: str):
        """Muestra estadísticas adicionales del dataset"""
        with st.expander("📈 Estadísticas Detalladas"):
            if group_col != "(Ninguno)" and group_col in df.columns:
                # Estadísticas por grupo
                stats = df.groupby(group_col)[dimensions].agg(['mean', 'std', 'min', 'max']).round(3)
                st.write(f"**Estadísticas por {group_col}:**")
                st.dataframe(stats, use_container_width=True)
            else:
                # Estadísticas globales
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Métrica Promedio", f"{df[dimensions].mean().mean():.3f}")
                
                with col2:
                    st.metric("Rango Promedio", f"{df[dimensions].max().mean() - df[dimensions].min().mean():.3f}")
                
                with col3:
                    st.metric("Desviación Promedio", f"{df[dimensions].std().mean():.3f}")
                
                # Top dimensiones por variabilidad
                variability = df[dimensions].std().sort_values(ascending=False)
                st.write("**Dimensiones por variabilidad:**")
                for dim, std_val in variability.head(3).items():
                    st.write(f"• {dim}: σ={std_val:.3f}")

# Instancia global
radar_manager = RadarChartManager()

# Función de interfaz compatible
def render(df: pd.DataFrame, key_prefix: str = "radar_"):
    """Función principal para renderizar radar"""
    radar_manager.render(df, key_prefix)

def _build_radar_chart(df: pd.DataFrame, dims: list[str], group_col: str | None = None, 
                      normalize: bool = True, show_points: bool = True, 
                      fill: str = 'toself') -> go.Figure:
    """Función legacy para compatibilidad"""
    return radar_manager.build_radar_chart(
        df=df, 
        dimensions=dims, 
        group_column=group_col,
        normalize=normalize, 
        show_points=show_points, 
        fill_area=(fill == 'toself')
    )