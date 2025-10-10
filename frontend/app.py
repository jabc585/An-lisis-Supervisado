import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import sys
import logging
from typing import Optional

# Asegurar que 'frontend/modules' esté importable
sys.path.append(str(Path(__file__).parent))

from modules.utils import validate_data as _validate_data
from modules.dashboard import show_dashboard as _show_dashboard
from modules.models import show_models as _show_models

# Configuración única de página
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide"
)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    """
    Carga de datos robusta manteniendo la lógica en app.
    Busca la base en rutas comunes para funcionar en local y Docker.
    """
    try:
        possible_paths = [
            Path("data/processed/airline_passenger_satisfaction.db"),
            Path(__file__).parents[1] / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path(__file__).parents[2] / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path.cwd() / "data" / "processed" / "airline_passenger_satisfaction.db",
        ]

        db_path = next((p for p in possible_paths if p.exists()), None)
        if db_path is None:
            st.error("❌ Base de datos no encontrada en las ubicaciones esperadas")
            st.info("Se intentaron las siguientes rutas:")
            for p in possible_paths:
                st.write(f"- {p} (Existe: {p.exists()})")
            return None

        conn = sqlite3.connect(str(db_path))
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='airline_passenger_satisfaction'")
            if not cursor.fetchone():
                st.error("❌ La tabla 'airline_passenger_satisfaction' no existe en la base de datos")
                return None

            df = pd.read_sql_query("SELECT * FROM airline_passenger_satisfaction", conn)
        finally:
            conn.close()

        if df.empty:
            st.warning("⚠️ La tabla no contiene datos")
            return None

        logger.info(f"Datos cargados: {len(df)} registros")
        return df

    except sqlite3.Error as e:
        st.error(f"❌ Error de base de datos: {str(e)}")
        logger.error(f"Database error: {str(e)}")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado al cargar datos: {str(e)}")
        logger.error(f"Unexpected error loading data: {str(e)}")
        return None


def validate_data(df: Optional[pd.DataFrame]) -> bool:
    return _validate_data(df)


def show_dashboard(df: pd.DataFrame):
    """Dashboard mejorado con filtros y métricas"""
    # Aplicar ajustes de columnas
    delay_col = None
    if 'Departure_Delay_in_Minutes' in df.columns:
        delay_col = 'Departure_Delay_in_Minutes'
    elif 'Departure_Delay' in df.columns:
        delay_col = 'Departure_Delay'

    if 'Overall_Rating' not in df.columns:
        rating_candidates = [
            'Inflight_wifi_service',
            'Departure_Arrival_time_convenient',
            'Ease_of_Online_booking',
            'Gate_location',
            'Food_and_drink',
            'Online_boarding',
            'Seat_comfort',
            'Inflight_entertainment',
            'On_board_service',
            'Leg_room_service',
            'Baggage_handling',
            'Checkin_service',
            'Inflight_service',
        ]
        rating_cols = [c for c in rating_candidates if c in df.columns]
        if rating_cols:
            df['Overall_Rating'] = df[rating_cols].mean(axis=1)

    if 'Satisfaction' in df.columns and df['Satisfaction'].dtype != 'object':
        try:
            df['Satisfaction'] = df['Satisfaction'].astype(str)
        except Exception:
            pass

    # Sidebar con filtros
    st.sidebar.header("Filtros")

    travel_types = ['All'] + list(df['Type_of_Travel'].dropna().unique())
    selected_travel = st.sidebar.selectbox('Tipo de Viaje:', travel_types)

    classes = ['All'] + list(df['Class'].dropna().unique())
    selected_class = st.sidebar.selectbox('Clase:', classes)

    filtered_df = df.copy()
    if selected_travel != 'All':
        filtered_df = filtered_df[filtered_df['Type_of_Travel'] == selected_travel]
    if selected_class != 'All':
        filtered_df = filtered_df[filtered_df['Class'] == selected_class]

    # Métricas
    col1, col2, col3 = st.columns(3)

    with col1:
        if 'Satisfaction' in filtered_df.columns and not filtered_df['Satisfaction'].empty:
            satisfaction_ratio = (filtered_df['Satisfaction'].value_counts(normalize=True) * 100).round(2)
            satisfied_pct = float(satisfaction_ratio.get('satisfied', 0))
            st.metric("Satisfacción General", f"{satisfied_pct}%")
        else:
            st.metric("Satisfacción General", "N/A")

    with col2:
        if delay_col and filtered_df[delay_col].notna().any():
            avg_delay = pd.to_numeric(filtered_df[delay_col], errors='coerce').mean()
            if pd.notna(avg_delay):
                st.metric("Retraso Promedio", f"{round(float(avg_delay), 2)} min")
            else:
                st.metric("Retraso Promedio", "N/A")
        else:
            st.metric("Retraso Promedio", "N/A")

    with col3:
        if 'Overall_Rating' in filtered_df.columns and filtered_df['Overall_Rating'].notna().any():
            avg_rating = pd.to_numeric(filtered_df['Overall_Rating'], errors='coerce').mean()
            if pd.notna(avg_rating):
                st.metric("Calificación Promedio", f"{round(float(avg_rating), 2)}/5")
            else:
                st.metric("Calificación Promedio", "N/A")
        else:
            st.metric("Calificación Promedio", "N/A")

    # Gráficos
    st.header("Análisis Detallado")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Satisfacción por Tipo de Viaje")
        if 'Type_of_Travel' in filtered_df.columns and 'Satisfaction' in filtered_df.columns:
            travel_satisfaction = pd.crosstab(filtered_df['Type_of_Travel'], filtered_df['Satisfaction'], normalize='index') * 100
            if 'satisfied' in travel_satisfaction.columns:
                st.bar_chart(travel_satisfaction['satisfied'])
            else:
                st.info("No hay registros 'satisfied' para el filtro actual")
        else:
            st.warning("Faltan columnas necesarias para este gráfico.")

    with col2:
        st.subheader("Satisfacción por Clase")
        if 'Class' in filtered_df.columns and 'Satisfaction' in filtered_df.columns:
            class_satisfaction = pd.crosstab(filtered_df['Class'], filtered_df['Satisfaction'], normalize='index') * 100
            if 'satisfied' in class_satisfaction.columns:
                st.bar_chart(class_satisfaction['satisfied'])
            else:
                st.info("No hay registros 'satisfied' para el filtro actual")
        else:
            st.warning("Faltan columnas necesarias para este gráfico.")

    # Tabla
    st.header("Datos Detallados")
    st.dataframe(filtered_df)


def show_models():
    return _show_models()


def main():
    """Aplicación principal que controla la navegación y módulos"""
    # Título principal
    st.title("✈️ Airline Passenger Satisfaction Analysis")

    # Sidebar para navegación
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/829/829445.png", width=80)
    st.sidebar.title("Navegación")
    app_mode = st.sidebar.selectbox(
        "Selecciona una sección",
        ["Dashboard Principal", "Modelos Base de ML"]
    )

    # Cargar datos una sola vez de forma segura
    df = load_data()

    # Validar datos antes de proceder
    if not validate_data(df):
        st.error("❌ No se pudieron cargar los datos necesarios. Verifica la base de datos.")
        return

    # Navegación entre módulos
    if app_mode == "Dashboard Principal":
        show_dashboard(df)
    elif app_mode == "Modelos Base de ML":
        show_models()


if __name__ == "__main__":
    main()