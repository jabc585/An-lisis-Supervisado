import streamlit as st
import pandas as pd
import sqlite3
import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración de la página
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide"
)

# Título principal
st.title("✈️ Airline Passenger Satisfaction Analysis")

# Función para obtener la ruta de la base de datos
def get_db_path():
    # Primero intentar desde variable de entorno
    db_path = os.getenv('DB_PATH')
    if db_path:
        return Path(db_path)
    
    # Si no hay variable de entorno, usar ruta relativa
    return Path(__file__).parents[1] / "data" / "processed" / "airline_passenger_satisfaction.db"

# Función para cargar los datos
@st.cache_data
def load_data():
    try:
        # Obtener ruta de la base de datos
        db_path = get_db_path()
        st.write(f"📁 Ruta de la base de datos: {db_path}")
        st.write(f"✓ La base de datos existe: {db_path.exists()}")
        
        if not db_path.exists():
            st.error("❌ No se encuentra el archivo de la base de datos.")
            st.write("📂 Contenido del directorio processed:")
            try:
                processed_dir = Path(__file__).parents[1] / "data" / "processed"
                if processed_dir.exists():
                    files = list(processed_dir.glob("*"))
                    st.write([str(f.name) for f in files])
                else:
                    st.error("❌ El directorio processed no existe")
            except Exception as dir_error:
                st.error(f"❌ Error al listar directorio: {str(dir_error)}")
            return None
        
        # Conexión a la base de datos
        st.write("🔄 Conectando a la base de datos...")
        conn = sqlite3.connect(db_path)
        
        # Verificar las tablas disponibles
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        st.write("📊 Tablas disponibles:", [table[0] for table in tables])
        
        # Cargar los datos
        query = "SELECT * FROM airline_passenger_satisfaction"
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        st.write(f"✅ Datos cargados exitosamente: {df.shape[0]} filas, {df.shape[1]} columnas")
        return df
        
    except sqlite3.Error as sql_error:
        st.error(f"❌ Error de SQLite: {str(sql_error)}")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado: {str(e)}")
        return None

# Cargar los datos
df = load_data()

if df is not None:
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
else:
    st.warning("⚠️ No se pudieron cargar los datos. Por favor, verifica la conexión a la base de datos.")
