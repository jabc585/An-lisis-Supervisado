import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules.data_loader import preprocess_data

def show_dashboard(df: pd.DataFrame):
    """Dashboard principal optimizado con Plotly"""
    st.title("✈️ Análisis de Satisfacción de Pasajeros")
    
    try:
        # Procesamiento en lote
        df_processed = preprocess_data(df)
        filters = setup_filters(df_processed)
        df_filtered = apply_filters(df_processed, filters)
        
        # Layout en columnas
        show_kpis(df_filtered)
        show_analysis(df_filtered)
        show_data_explorer(df_filtered)
        
    except Exception as e:
        st.error(f"❌ Error en dashboard: {str(e)}")

def setup_filters(df: pd.DataFrame) -> dict:
    """Filtros optimizados"""
    st.sidebar.header("🎛️ Filtros Avanzados")
    
    filters = {}
    filter_configs = [
        ('Type_of_Travel', 'Tipo de Viaje', 'Todos'),
        ('Class', 'Clase', 'Todas'),
        ('Customer_Type', 'Tipo de Cliente', 'Todos'),
    ]
    
    for col, label, default in filter_configs:
        if col in df.columns:
            options = ['Todos'] + sorted(df[col].unique().tolist())
            filters[col.lower()] = st.sidebar.selectbox(label, options, help=f"Filtrar por {label}")
    
    # Filtro numérico para edad
    if 'Age' in df.columns:
        min_age, max_age = int(df['Age'].min()), int(df['Age'].max())
        age_range = st.sidebar.slider("Rango de Edad", min_age, max_age, (min_age, max_age))
        filters['age_range'] = age_range
    
    return filters

def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Aplicación eficiente de filtros"""
    df_filtered = df.copy()
    
    # Filtros categóricos
    categorical_mapping = {
        'type_of_travel': 'Type_of_Travel',
        'class': 'Class', 
        'customer_type': 'Customer_Type'
    }
    
    for filter_key, col_name in categorical_mapping.items():
        if filters.get(filter_key) and filters[filter_key] != 'Todos':
            df_filtered = df_filtered[df_filtered[col_name] == filters[filter_key]]
    
    # Filtro de edad
    if 'age_range' in filters:
        min_age, max_age = filters['age_range']
        df_filtered = df_filtered[(df_filtered['Age'] >= min_age) & (df_filtered['Age'] <= max_age)]
    
    return df_filtered

def show_kpis(df: pd.DataFrame):
    """KPIs optimizados con métricas avanzadas"""
    st.header("📊 Métricas Clave")
    
    if df.empty:
        st.warning("⚠️ No hay datos con los filtros aplicados")
        return
    
    cols = st.columns(4)
    
    with cols[0]:
        satisfaction_rate = calculate_satisfaction_rate(df)
        st.metric("Satisfacción", f"{satisfaction_rate:.1f}%")
    
    with cols[1]:
        avg_delay = calculate_avg_delay(df)
        st.metric("Retraso Promedio", f"{avg_delay:.1f} min")
    
    with cols[2]:
        avg_rating = calculate_avg_rating(df)
        st.metric("Rating Promedio", f"{avg_rating:.2f}/5")
    
    with cols[3]:
        total_passengers = len(df)
        st.metric("Total Pasajeros", f"{total_passengers:,}")

def calculate_satisfaction_rate(df: pd.DataFrame) -> float:
    """Calcula tasa de satisfacción optimizada"""
    if 'Satisfaction' not in df.columns or df.empty:
        return 0.0
    
    satisfaction_map = {'satisfied': 1, '1': 1, 'neutral or dissatisfied': 0, '0': 0}
    df['satisfaction_numeric'] = df['Satisfaction'].map(satisfaction_map).fillna(0)
    return df['satisfaction_numeric'].mean() * 100

def calculate_avg_delay(df: pd.DataFrame) -> float:
    """Calcula retraso promedio"""
    delay_cols = ['Departure_Delay_in_Minutes', 'Arrival_Delay_in_Minutes']
    for col in delay_cols:
        if col in df.columns:
            return pd.to_numeric(df[col], errors='coerce').mean()
    return 0.0

def calculate_avg_rating(df: pd.DataFrame) -> float:
    """Calcula rating promedio"""
    if 'Overall_Rating' in df.columns:
        return pd.to_numeric(df['Overall_Rating'], errors='coerce').mean()
    
    # Calcular rating si no existe
    rating_cols = [col for col in df.columns if 'service' in col.lower() or 'rating' in col.lower()]
    if rating_cols:
        numeric_ratings = df[rating_cols].apply(pd.to_numeric, errors='coerce')
        return numeric_ratings.mean().mean()
    
    return 0.0

def show_analysis(df: pd.DataFrame):
    """Análisis con gráficos Plotly interactivos"""
    st.header("📈 Análisis Visual")
    
    if df.empty:
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        plot_satisfaction_by_category(df, 'Type_of_Travel', '🛫 Satisfacción por Tipo de Viaje')
    
    with col2:
        plot_satisfaction_by_category(df, 'Class', '💺 Satisfacción por Clase')
    
    # Gráfico adicional de distribución de edad
    st.subheader("📊 Distribución de Edad vs Satisfacción")
    plot_age_satisfaction(df)

def plot_satisfaction_by_category(df: pd.DataFrame, category_col: str, title: str):
    """Gráfico de satisfacción por categoría"""
    if category_col not in df.columns or 'Satisfaction' not in df.columns:
        st.info("ℹ️ Datos insuficientes")
        return
    
    try:
        # Preparar datos
        cross_tab = pd.crosstab(df[category_col], df['Satisfaction'], normalize='index') * 100
        
        # Crear gráfico Plotly
        fig = px.bar(
            cross_tab, 
            x=cross_tab.index,
            y=cross_tab.columns[0] if len(cross_tab.columns) > 0 else cross_tab.columns,
            title=title,
            labels={'value': 'Porcentaje %', 'x': category_col}
        )
        
        fig.update_layout(showlegend=True, height=300)
        st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error en gráfico: {str(e)}")

def plot_age_satisfaction(df: pd.DataFrame):
    """Gráfico de edad vs satisfacción"""
    if 'Age' not in df.columns or 'Satisfaction' not in df.columns:
        return
    
    try:
        fig = px.violin(
            df, 
            x='Satisfaction', 
            y='Age', 
            color='Satisfaction',
            box=True,
            points="all",
            title="Distribución de Edad por Nivel de Satisfacción"
        )
        st.plotly_chart(fig, use_container_width=True)
    except Exception:
        # Fallback a gráfico simple
        st.bar_chart(df.groupby('Satisfaction')['Age'].mean())

def show_data_explorer(df: pd.DataFrame):
    """Explorador de datos optimizado"""
    st.header("🔍 Explorador de Datos")
    
    if df.empty:
        return
    
    # Controles de visualización
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        show_rows = st.selectbox("Mostrar filas:", [100, 500, 1000, "Todas"])
    
    with col2:
        selected_columns = st.multiselect(
            "Columnas a mostrar:",
            df.columns.tolist(),
            default=df.columns[:6].tolist()  # Primeras 6 columnas por defecto
        )
    
    # Aplicar filtros de visualización
    display_df = df if show_rows == "Todas" else df.head(int(show_rows))
    display_df = display_df[selected_columns] if selected_columns else display_df
    
    # Mostrar datos con opciones avanzadas
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=400
    )
    
    # Estadísticas rápidas
    with st.expander("📈 Estadísticas Rápidas"):
        if not display_df.empty:
            st.write(f"**Forma:** {display_df.shape[0]} filas × {display_df.shape[1]} columnas")
            st.write(f"**Memoria usada:** {display_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")