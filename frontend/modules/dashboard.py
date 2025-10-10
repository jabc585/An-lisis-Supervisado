import streamlit as st
import pandas as pd
from modules.data_loader import preprocess_data

def show_dashboard(df: pd.DataFrame):
    """
    Módulo del dashboard principal
    """
    st.title("✈️ Airline Passenger Satisfaction Analysis")
    
    try:
        # Preprocesar datos
        df_processed = preprocess_data(df)
        
        # Sidebar con filtros
        filters_applied = setup_filters(df_processed)
        df_filtered = apply_filters(df_processed, filters_applied)
        
        # Mostrar métricas y análisis
        show_kpis(df_filtered)
        show_analysis(df_filtered)
        show_data_table(df_filtered)
        
    except Exception as e:
        st.error(f"❌ Error en el dashboard: {str(e)}")
        st.info("🔧 Por favor, contacta al administrador del sistema")

def setup_filters(df: pd.DataFrame) -> dict:
    """
    Configura los filtros del sidebar
    """
    st.sidebar.header("🔧 Filtros")
    
    filters = {}
    
    # Filtro por tipo de viaje
    if 'Type_of_Travel' in df.columns:
        travel_types = ['Todos'] + sorted(df['Type_of_Travel'].unique().tolist())
        filters['travel_type'] = st.sidebar.selectbox(
            'Tipo de Viaje:', 
            travel_types,
            help="Filtrar por tipo de viaje"
        )
    
    # Filtro por clase
    if 'Class' in df.columns:
        classes = ['Todas'] + sorted(df['Class'].unique().tolist())
        filters['class'] = st.sidebar.selectbox(
            'Clase:', 
            classes,
            help="Filtrar por clase de vuelo"
        )
    
    return filters

def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """
    Aplica filtros al DataFrame
    """
    df_filtered = df.copy()
    
    # Aplicar filtro de tipo de viaje
    if 'travel_type' in filters and filters['travel_type'] != 'Todos':
        df_filtered = df_filtered[df_filtered['Type_of_Travel'] == filters['travel_type']]
    
    # Aplicar filtro de clase
    if 'class' in filters and filters['class'] != 'Todas':
        df_filtered = df_filtered[df_filtered['Class'] == filters['class']]
    
    return df_filtered

def show_kpis(df: pd.DataFrame):
    """
    Muestra los KPIs principales
    """
    st.header("📊 Métricas Principales")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        show_satisfaction_metric(df)
    
    with col2:
        show_delay_metric(df)
    
    with col3:
        show_rating_metric(df)

def show_satisfaction_metric(df: pd.DataFrame):
    """Métrica de satisfacción"""
    if 'Satisfaction' in df.columns and not df.empty:
        try:
            satisfaction_counts = df['Satisfaction'].value_counts(normalize=True) * 100
            satisfied_pct = float(satisfaction_counts.get('satisfied', satisfaction_counts.get('1', 0)))
            st.metric(
                "Satisfacción General", 
                f"{satisfied_pct:.1f}%",
                delta=f"{satisfied_pct - 50:.1f}% vs neutral" if satisfied_pct else None
            )
        except Exception:
            st.metric("Satisfacción General", "N/A")
    else:
        st.metric("Satisfacción General", "N/A")

def show_delay_metric(df: pd.DataFrame):
    """Métrica de retrasos"""
    delay_columns = ['Departure_Delay_in_Minutes', 'Arrival_Delay_in_Minutes']
    available_delay_cols = [col for col in delay_columns if col in df.columns]
    
    if available_delay_cols and not df.empty:
        try:
            avg_delay = pd.to_numeric(df[available_delay_cols[0]], errors='coerce').mean()
            if pd.notna(avg_delay):
                st.metric("Retraso Promedio Salida", f"{avg_delay:.1f} min")
            else:
                st.metric("Retraso Promedio", "N/A")
        except Exception:
            st.metric("Retraso Promedio", "N/A")
    else:
        st.metric("Retraso Promedio", "N/A")

def show_rating_metric(df: pd.DataFrame):
    """Métrica de calificación"""
    if 'Overall_Rating' in df.columns and not df.empty:
        try:
            avg_rating = pd.to_numeric(df['Overall_Rating'], errors='coerce').mean()
            if pd.notna(avg_rating):
                st.metric("Calificación Promedio", f"{avg_rating:.2f}/5")
            else:
                st.metric("Calificación Promedio", "N/A")
        except Exception:
            st.metric("Calificación Promedio", "N/A")
    else:
        st.metric("Calificación Promedio", "N/A")

def show_analysis(df: pd.DataFrame):
    """
    Muestra análisis y gráficos
    """
    st.header("📈 Análisis Detallado")
    
    if df.empty:
        st.warning("⚠️ No hay datos para mostrar con los filtros aplicados")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        show_travel_satisfaction(df)
    
    with col2:
        show_class_satisfaction(df)

def show_travel_satisfaction(df: pd.DataFrame):
    """Satisfacción por tipo de viaje"""
    st.subheader("🛫 Satisfacción por Tipo de Viaje")
    
    if 'Type_of_Travel' in df.columns and 'Satisfaction' in df.columns:
        try:
            travel_satisfaction = pd.crosstab(
                df['Type_of_Travel'], 
                df['Satisfaction'], 
                normalize='index'
            ) * 100
            
            if 'satisfied' in travel_satisfaction.columns:
                st.bar_chart(travel_satisfaction['satisfied'])
            elif '1' in travel_satisfaction.columns:
                st.bar_chart(travel_satisfaction['1'])
            else:
                st.info("📊 No hay datos de satisfacción para mostrar")
        except Exception as e:
            st.error(f"Error generando gráfico: {str(e)}")
    else:
        st.info("ℹ️ Datos insuficientes para el análisis")

def show_class_satisfaction(df: pd.DataFrame):
    """Satisfacción por clase"""
    st.subheader("💺 Satisfacción por Clase")
    
    if 'Class' in df.columns and 'Satisfaction' in df.columns:
        try:
            class_satisfaction = pd.crosstab(
                df['Class'], 
                df['Satisfaction'], 
                normalize='index'
            ) * 100
            
            if 'satisfied' in class_satisfaction.columns:
                st.bar_chart(class_satisfaction['satisfied'])
            elif '1' in class_satisfaction.columns:
                st.bar_chart(class_satisfaction['1'])
            else:
                st.info("📊 No hay datos de satisfacción para mostrar")
        except Exception as e:
            st.error(f"Error generando gráfico: {str(e)}")
    else:
        st.info("ℹ️ Datos insuficientes para el análisis")

def show_data_table(df: pd.DataFrame):
    """
    Muestra tabla de datos con controles
    """
    st.header("📋 Datos Detallados")
    
    if df.empty:
        st.warning("⚠️ No hay datos para mostrar")
        return
    
    # Controles para la tabla
    col1, col2 = st.columns([1, 3])
    
    with col1:
        show_rows = st.selectbox(
            "Mostrar filas:",
            [100, 500, 1000, "Todas"],
            help="Selecciona cuántas filas mostrar"
        )
    
    # Aplicar límite de filas
    if show_rows != "Todas":
        df_display = df.head(int(show_rows))
    else:
        df_display = df
    
    # Mostrar tabla con información
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True
    )
    
    # Información adicional
    st.caption(f"Mostrando {len(df_display)} de {len(df)} registros")