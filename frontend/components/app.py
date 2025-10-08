import streamlit as st
import pandas as pd
import numpy as np
# Importa librerías de visualización aquí si las usas (e.g., import plotly.express as px)

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Dashboard de Predicciones",
    page_icon="✈️",
    layout="wide", # Usa el ancho completo de la pantalla
    initial_sidebar_state="expanded"
)

# --- Variables disponibles para el desplegable ---
VARIABLES_PREDICCION = {
    "Embarque en línea": "Online boarding",
    "Servicio WiFi a bordo": "Inflight wifi service",
    "Clase: Negocios": "Class_Business",
    "Tipo de viaje: Personal": "Type of travel_personal Travel",
    "Entretenimiento a bordo": "Inflight entertainment",
    "Tipo de viaje: Negocios": "Type of travel_Business travel",
}

# --- Título principal del Dashboard ---
st.title("✈️ Dashboard Interactivo de Predicciones")
st.markdown("Utiliza el menú lateral para seleccionar la variable de predicción y visualizar los resultados.")

# ----------------------------------------------------------------------
# --- Menú Lateral (Sidebar) ---
# ----------------------------------------------------------------------

st.sidebar.header("Opciones de Visualización")

# Desplegable para seleccionar la variable
st.sidebar.subheader("Selección de Variable")

# Mapea las claves (nombres amigables) a los valores (nombres técnicos)
nombre_amigable_seleccionado = st.sidebar.selectbox(
    "Selecciona una variable para analizar su impacto:",
    list(VARIABLES_PREDICCION.keys())
)

# Obtener el nombre técnico de la variable seleccionada
variable_tecnica_seleccionada = VARIABLES_PREDICCION.get(nombre_amigable_seleccionado)

# Mostrar la variable seleccionada como feedback
st.sidebar.markdown("---")
st.sidebar.info(f"""
    **Variable Actual:**
    **{nombre_amigable_seleccionado}**
    (Nombre técnico: `{variable_tecnica_seleccionada}`)
""")

# ----------------------------------------------------------------------
# --- Contenido Principal del Dashboard ---
# ----------------------------------------------------------------------

st.header("Análisis de la Variable Seleccionada")

if variable_tecnica_seleccionada:
    st.success(f"Estás visualizando los datos relacionados con la variable: **{nombre_amigable_seleccionado}**")
else:
    st.warning("Por favor, selecciona una variable del menú lateral para comenzar el análisis.")

# Crear tres columnas para organizar las gráficas
col1, col2, col3 = st.columns(3)

# ----------------------------------------------------------------------
# --- Placeholders para Gráficas (Comentados) ---
# ----------------------------------------------------------------------

with col1:
    st.subheader("Gráfica 1: Distribución de la Variable")
    # Este es el contenedor donde irá tu primera gráfica.
    # Por ejemplo, una gráfica de barras o un histograma para ver
    # cómo se distribuyen los valores de la variable seleccionada.
    
    # ------------------------------------------------------------------
    # # EJEMPLO (Descomentar y reemplazar con tus datos reales):
    # # df_data = pd.DataFrame(np.random.rand(100), columns=['Value'])
    # # fig1 = px.histogram(df_data, x="Value", title="Distribución de Frecuencia")
    # # st.plotly_chart(fig1, use_container_width=True)
    # ------------------------------------------------------------------
    
    st.markdown("""
        <div style='background-color: #e6f3ff; padding: 20px; border-radius: 10px; border-left: 5px solid #1e40af;'>
            **[Placeholder Gráfica 1]** <br>
            Aquí se mostrará la **distribución** de la variable: **{nombre_amigable_seleccionado}**.
            (e.g., Gráfico de Barras o Histograma)
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")

with col2:
    st.subheader("Gráfica 2: Impacto y Correlación")
    # Aquí puedes mostrar una gráfica que relacione la variable seleccionada
    # con la variable objetivo de tu modelo de predicción.
    # e.g., Un diagrama de dispersión o una gráfica de pastel de proporciones.
    
    # ------------------------------------------------------------------
    # # EJEMPLO (Descomentar y reemplazar con tus datos reales):
    # # df_proporcion = pd.DataFrame({'Categoría': ['Sí', 'No'], 'Valor': [0.7, 0.3]})
    # # fig2 = px.pie(df_proporcion, names='Categoría', values='Valor', title="Proporción del Resultado")
    # # st.plotly_chart(fig2, use_container_width=True)
    # ------------------------------------------------------------------
    
    st.markdown("""
        <div style='background-color: #fff0e6; padding: 20px; border-radius: 10px; border-left: 5px solid #ff6600;'>
            **[Placeholder Gráfica 2]** <br>
            Aquí se mostrará el **impacto** de la variable en el resultado.
            (e.g., Gráfico de Pastel o Box Plot)
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")

with col3:
    st.subheader("Gráfica 3: Métricas del Modelo")
    # Esta columna puede ser para una visualización más técnica del modelo,
    # como una matriz de confusión o una curva ROC.
    
    # ------------------------------------------------------------------
    # # EJEMPLO (Descomentar y reemplazar con tus datos reales):
    # # data_roc = {'FPR': [0, 0.1, 0.5, 1], 'TPR': [0, 0.6, 0.8, 1]}
    # # fig3 = px.line(data_roc, x='FPR', y='TPR', title='Curva ROC (Área 0.85)')
    # # st.plotly_chart(fig3, use_container_width=True)
    # ------------------------------------------------------------------
    
    st.markdown("""
        <div style='background-color: #e6ffe6; padding: 20px; border-radius: 10px; border-left: 5px solid #28a745;'>
            **[Placeholder Gráfica 3]** <br>
            Aquí se mostrarán **métricas del modelo** relacionadas con la predicción.
            (e.g., Matriz de Confusión o Curva ROC)
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")


# ----------------------------------------------------------------------
# --- Sección de Métricas Clave y Resumen ---
# ----------------------------------------------------------------------

st.header("Resumen del Modelo")

# Ejemplo de uso de métricas con st.metric
st.metric(label="Precisión del Modelo (Accuracy)", value="87.5%", delta="1.2% respecto al mes pasado")

col_metric_1, col_metric_2, col_metric_3 = st.columns(3)

with col_metric_1:
    st.metric(label="F1-Score", value="0.86")

with col_metric_2:
    st.metric(label="Número de Predicciones", value="15,489")

with col_metric_3:
    st.metric(label="Modelo Utilizado", value="Random Forest")
    
st.markdown("""
    ---
    **Nota:** Para implementar las gráficas, necesitarás cargar tus datos reales y usar librerías de visualización compatibles con Streamlit, como **Plotly Express** o **Altair**. Descomenta y adapta la sección de ejemplos dentro de los placeholders de las gráficas (col1, col2, col3).
""")
