import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from typing import Optional, List, Dict, Any
import numpy as np

class ViolinChartManager:
    """Gestor optimizado para gráficos de violín con Plotly"""
    
    def __init__(self):
        self.default_numeric_cols = []
        self.default_categorical_cols = []
    
    def _analyze_dataset(self, df: pd.DataFrame) -> Dict[str, List]:
        """Analiza el dataset para sugerencias inteligentes"""
        numeric_cols = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
        categorical_cols = [col for col in df.columns if not pd.api.types.is_numeric_dtype(df[col])]
        
        # Ordenar columnas por variabilidad (más interesantes primero)
        if numeric_cols:
            variability = {col: df[col].std() if df[col].std() > 0 else 0.1 for col in numeric_cols}
            numeric_cols = sorted(numeric_cols, key=lambda x: variability.get(x, 0), reverse=True)
        
        if categorical_cols:
            # Preferir columnas con menos categorías para mejor visualización
            category_count = {col: df[col].nunique() for col in categorical_cols}
            categorical_cols = sorted(categorical_cols, key=lambda x: category_count.get(x, 0))
        
        return {
            'numeric': numeric_cols,
            'categorical': categorical_cols,
            'numeric_variability': variability if numeric_cols else {},
            'category_counts': category_count if categorical_cols else {}
        }
    
    def _build_violin_chart(
        self,
        df: pd.DataFrame,
        y_column: str,
        x_column: Optional[str] = None,
        color_column: Optional[str] = None,
        show_points: bool = False,
        show_box: bool = True,
        orientation: str = "v",
        color_theme: str = "plotly"
    ) -> go.Figure:
        """Construye gráfico de violín optimizado con validaciones"""
        
        # Validaciones
        if y_column not in df.columns:
            raise ValueError(f"Columna Y '{y_column}' no encontrada")
        
        if x_column and x_column not in df.columns:
            raise ValueError(f"Columna X '{x_column}' no encontrada")
        
        if color_column and color_column not in df.columns:
            raise ValueError(f"Columna color '{color_column}' no encontrada")
        
        # Preparar datos
        plot_df = df.copy()
        
        # Limitar categorías si hay muchas para mejor rendimiento
        if x_column and plot_df[x_column].nunique() > 10:
            top_categories = plot_df[x_column].value_counts().head(10).index
            plot_df = plot_df[plot_df[x_column].isin(top_categories)]
            st.warning(f"⚠️ Mostrando solo top 10 categorías de {x_column}")
        
        if color_column and plot_df[color_column].nunique() > 8:
            top_colors = plot_df[color_column].value_counts().head(8).index
            plot_df = plot_df[plot_df[color_column].isin(top_colors)]
            st.warning(f"🎨 Mostrando solo top 8 colores de {color_column}")
        
        try:
            # Construir figura base
            if orientation == "v":
                fig = px.violin(
                    plot_df,
                    y=y_column,
                    x=x_column,
                    color=color_column,
                    points="all" if show_points else False,
                    box=show_box,
                    template=color_theme,
                    title=f"Distribución de {y_column}" + 
                          (f" por {x_column}" if x_column else "") +
                          (f" y {color_column}" if color_column else "")
                )
            else:
                fig = px.violin(
                    plot_df,
                    x=y_column,
                    y=x_column,
                    color=color_column,
                    points="all" if show_points else False,
                    box=show_box,
                    template=color_theme,
                    orientation='h',
                    title=f"Distribución de {y_column}" + 
                          (f" por {x_column}" if x_column else "") +
                          (f" y {color_column}" if color_column else "")
                )
            
            # Optimizaciones de layout
            fig.update_layout(
                margin=dict(l=20, r=20, t=60, b=20),
                showlegend=bool(color_column),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ) if color_column else None,
                height=500
            )
            
            # Mejoras de tooltips
            fig.update_traces(
                hovertemplate=f"<b>{y_column}</b>: %{{y:.2f}}<extra></extra>" if orientation == "v" else
                             f"<b>{y_column}</b>: %{{x:.2f}}<extra></extra>"
            )
            
            return fig
            
        except Exception as e:
            st.error(f"❌ Error construyendo gráfico: {str(e)}")
            # Fallback a gráfico simple
            return self._build_simple_violin(plot_df, y_column, x_column, orientation)
    
    def _build_simple_violin(self, df: pd.DataFrame, y_col: str, x_col: Optional[str], orientation: str) -> go.Figure:
        """Gráfico de violín simplificado como fallback"""
        if x_col:
            if orientation == "v":
                fig = go.Figure(data=go.Violin(
                    y=df[y_col], x=df[x_col], box_visible=True, meanline_visible=True
                ))
            else:
                fig = go.Figure(data=go.Violin(
                    x=df[y_col], y=df[x_col], box_visible=True, meanline_visible=True
                ))
        else:
            if orientation == "v":
                fig = go.Figure(data=go.Violin(y=df[y_col], box_visible=True, meanline_visible=True))
            else:
                fig = go.Figure(data=go.Violin(x=df[y_col], box_visible=True, meanline_visible=True))
        
        fig.update_layout(title=f"Distribución de {y_col}")
        return fig
    
    def _get_statistical_summary(self, df: pd.DataFrame, y_col: str, group_col: Optional[str] = None) -> pd.DataFrame:
        """Calcula resumen estadístico para el dataset"""
        if group_col and group_col in df.columns:
            stats = df.groupby(group_col)[y_col].agg([
                'count', 'mean', 'std', 'min', 'max', 
                lambda x: x.quantile(0.25), lambda x: x.quantile(0.75)
            ]).round(3)
            stats.columns = ['Count', 'Mean', 'Std', 'Min', 'Max', 'Q25', 'Q75']
        else:
            stats = pd.DataFrame({
                'Count': [len(df)],
                'Mean': [df[y_col].mean()],
                'Std': [df[y_col].std()],
                'Min': [df[y_col].min()],
                'Max': [df[y_col].max()],
                'Q25': [df[y_col].quantile(0.25)],
                'Q75': [df[y_col].quantile(0.75)]
            }, index=['Global'])
        
        return stats
    
    def render(self, df: pd.DataFrame, key_prefix: str = "violin_"):
        """Interfaz principal optimizada para Streamlit"""
        
        st.header("🎻 Gráfico de Violín Interactivo")
        
        # Análisis inicial del dataset
        dataset_analysis = self._analyze_dataset(df)
        
        if not dataset_analysis['numeric']:
            st.error("❌ No hay columnas numéricas en el dataset para visualizar")
            return
        
        # Sidebar optimizado
        with st.sidebar:
            st.header("⚙️ Configuración del Violín")
            
            # Selección de variable Y (numérica) con sugerencias
            y_col = st.selectbox(
                "📊 Variable numérica (Y):",
                options=dataset_analysis['numeric'],
                index=0,
                help="Selecciona la variable numérica a analizar",
                key=f"{key_prefix}y"
            )
            
            # Selectores para X y Color con opciones inteligentes
            x_col = st.selectbox(
                "📈 Variable categórica (X - opcional):",
                options=["(Ninguno)"] + dataset_analysis['categorical'],
                index=0,
                help="Agrupa la distribución por categorías",
                key=f"{key_prefix}x"
            )
            
            color_col = st.selectbox(
                "🎨 Variable para color (opcional):",
                options=["(Ninguno)"] + dataset_analysis['categorical'],
                index=0,
                help="Divide la distribución por colores",
                key=f"{key_prefix}color"
            )
            
            # Opciones de visualización en expander
            with st.expander("🎛️ Opciones Avanzadas", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    show_points = st.checkbox(
                        "Mostrar puntos",
                        value=False,
                        help="Muestra puntos individuales de datos",
                        key=f"{key_prefix}points"
                    )
                    show_box = st.checkbox(
                        "Mostrar box plot",
                        value=True,
                        help="Muestra box plot interno",
                        key=f"{key_prefix}box"
                    )
                
                with col2:
                    orientation = st.radio(
                        "Orientación:",
                        options=["Vertical", "Horizontal"],
                        index=0,
                        horizontal=True,
                        key=f"{key_prefix}orient"
                    )
                    color_theme = st.selectbox(
                        "Tema de color:",
                        options=["plotly", "plotly_white", "plotly_dark"],
                        index=0,
                        key=f"{key_prefix}theme"
                    )
            
            # Filtros opcionales para mejorar rendimiento
            with st.expander("🔍 Filtros de Datos", expanded=False):
                if dataset_analysis['numeric']:
                    min_val = float(df[y_col].min())
                    max_val = float(df[y_col].max())
                    data_range = st.slider(
                        f"Rango de {y_col}:",
                        min_val, max_val, (min_val, max_val),
                        key=f"{key_prefix}range"
                    )
                else:
                    data_range = None
        
        # Aplicar filtros si se especificaron
        plot_df = df.copy()
        if data_range:
            plot_df = plot_df[(plot_df[y_col] >= data_range[0]) & (plot_df[y_col] <= data_range[1])]
        
        # Construir y mostrar gráfico
        try:
            fig = self._build_violin_chart(
                df=plot_df,
                y_column=y_col,
                x_column=None if x_col == "(Ninguno)" else x_col,
                color_column=None if color_col == "(Ninguno)" else color_col,
                show_points=show_points,
                show_box=show_box,
                orientation="v" if orientation == "Vertical" else "h",
                color_theme=color_theme
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Mostrar estadísticas detalladas
            self._show_statistical_analysis(plot_df, y_col, x_col)
            
        except Exception as e:
            st.error(f"❌ Error generando gráfico de violín: {str(e)}")
            st.info("💡 Intenta seleccionar diferentes variables o ajustar los filtros")
    
    def _show_statistical_analysis(self, df: pd.DataFrame, y_col: str, x_col: Optional[str]):
        """Muestra análisis estadístico detallado"""
        
        with st.expander("📊 Análisis Estadístico Detallado", expanded=False):
            
            # Resumen estadístico
            group_col = None if x_col == "(Ninguno)" else x_col
            stats = self._get_statistical_summary(df, y_col, group_col)
            
            st.write(f"**Resumen estadístico de {y_col}:**")
            st.dataframe(stats, use_container_width=True)
            
            # Histograma adicional para contexto
            col1, col2 = st.columns([2, 1])
            
            with col1:
                hist_fig = px.histogram(
                    df, 
                    x=y_col, 
                    title=f"Distribución de {y_col}",
                    template="plotly_white"
                )
                hist_fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(hist_fig, use_container_width=True)
            
            with col2:
                # Métricas rápidas
                st.metric("📐 Media", f"{df[y_col].mean():.2f}")
                st.metric("📊 Mediana", f"{df[y_col].median():.2f}")
                st.metric("🎯 Desviación", f"{df[y_col].std():.2f}")
                st.metric("🔢 Muestra", f"{len(df):,}")

# Instancia global para reutilización
violin_manager = ViolinChartManager()

# Funciones legacy para compatibilidad
def render(df: pd.DataFrame, key_prefix: str = "violin_"):
    """Función principal para renderizar violín"""
    violin_manager.render(df, key_prefix)

def _build_violin_chart(
    df: pd.DataFrame,
    y_col: str,
    x_col: str | None = None,
    color_col: str | None = None,
    show_points: bool = True,
    show_box: bool = True,
    orientation: str = "v"
):
    """Función legacy para compatibilidad"""
    return violin_manager._build_violin_chart(
        df=df,
        y_column=y_col,
        x_column=x_col,
        color_column=color_col,
        show_points=show_points,
        show_box=show_box,
        orientation=orientation
    )

# --- Minimal utility retained for compatibility with app.py ---
def validate_data(df: Optional[pd.DataFrame]) -> bool:
    """Valida que los datos sean adecuados para el análisis.

    Requerido por `frontend/app.py`.
    """
    if df is None:
        return False
    if df.empty:
        return False
    required_columns = ['Satisfaction', 'Type_of_Travel', 'Class']
    for col in required_columns:
        if col not in df.columns:
            return False
    return True