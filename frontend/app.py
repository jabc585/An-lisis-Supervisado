import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path

# Configuración de la página
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide"
)

# Título principal
st.title("✈️ Airline Passenger Satisfaction Analysis")

# Función para cargar los datos
@st.cache_data
def load_data():
    try:
        # Ruta a la base de datos
        db_path = Path(__file__).parents[1] / "data" / "processed" / "airline_passenger_satisfaction.db"
        st.write(f"Intentando acceder a la base de datos en: {db_path}")
        st.write(f"La base de datos existe: {db_path.exists()}")
        
        # Conexión a la base de datos
        conn = sqlite3.connect(db_path)
        query = "SELECT * FROM airline_passenger_satisfaction"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error en load_data: {str(e)}")
        st.write("Contenido del directorio data/processed:")
        try:
            processed_dir = Path(__file__).parents[1] / "data" / "processed"
            st.write([str(p) for p in processed_dir.iterdir()])
        except Exception as dir_error:
            st.error(f"Error al listar directorio: {str(dir_error)}")
        raise e

# Cargar los datos
try:
    df = load_data()
    
    # Sidebar con filtros
    st.sidebar.header("Filtros")
    
    # Filtro por tipo de viaje
    travel_types = ['All'] + list(df['Type_of_Travel'].unique())
    selected_travel = st.sidebar.selectbox('Tipo de Viaje:', travel_types)
    
    # Filtro por clase
    classes = ['All'] + list(df['Class'].unique())
    selected_class = st.sidebar.selectbox('Clase:', classes)
    
    # Aplicar filtros
    if selected_travel != 'All':
        df = df[df['Type_of_Travel'] == selected_travel]
    if selected_class != 'All':
        df = df[df['Class'] == selected_class]
    
    # Mostrar métricas principales
    col1, col2, col3 = st.columns(3)
    
    with col1:
        satisfaction_ratio = (df['Satisfaction'].value_counts(normalize=True) * 100).round(2)
        st.metric("Satisfacción General", f"{satisfaction_ratio['satisfied']}%")
    
    with col2:
        avg_delay = df['Departure_Delay'].mean().round(2)
        st.metric("Retraso Promedio", f"{avg_delay} min")
    
    with col3:
        avg_rating = df['Overall_Rating'].mean().round(2)
        st.metric("Calificación Promedio", f"{avg_rating}/5")
    
    # Gráficos
    st.header("Análisis Detallado")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Satisfacción por Tipo de Viaje")
        travel_satisfaction = pd.crosstab(df['Type_of_Travel'], df['Satisfaction'], normalize='index') * 100
        st.bar_chart(travel_satisfaction['satisfied'])
    
    with col2:
        st.subheader("Satisfacción por Clase")
        class_satisfaction = pd.crosstab(df['Class'], df['Satisfaction'], normalize='index') * 100
        st.bar_chart(class_satisfaction['satisfied'])
    
    # Tabla de datos
    st.header("Datos Detallados")
    st.dataframe(df)

except Exception as e:
    st.error(f"Error al cargar los datos: {str(e)}")
    st.info("Por favor, asegúrate de que la base de datos existe y está accesible.")