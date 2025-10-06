import streamlit as st
import pandas as pd
# import pickle # El modelo sigue comentado hasta que lo tengas listo

# --- Código CSS Inyectado con la Paleta y Estilo de Widgets ---
custom_css = """
<style>
/* PALETA DE COLORES:
   Fondo Principal: #A6A6A6 (Quicksilver)
   Fondo Sidebar: #BFAB93 (Papyrus Map)
   Texto Principal: #E2E2E2 (Platinum)
   Acento/Borde: #BF925A (Ash gray) / #BF925A (French gray)
*/

/* 1. Contenedor Principal: Fondo Oscuro (Quicksilver) */
.main {
    background-color: #1C0F13; 
    padding: 20px;
}

/* 2. Barra Lateral (Sidebar): Fondo Gris Oscuro (Slate gray) */
[data-testid="stSidebar"] {
    background-color: #6E7E85; 
    border-right: 1px solid #B7CECE; 
    padding-top: 20px;
}

/* 3. Títulos y Texto General: Texto Principal Claro (Platinum) */
/* Selector amplio para todas las etiquetas y textos */
label, h1, h2, h3, h4, [data-testid="stText"], [data-testid="stForm"] label, [data-testid="stSidebar"] label, [data-testid="stSidebar"] div, div.st-emotion-cache-1jm6g9 {
    color: #E2E2E2 !important; 
}
/* Aseguramos que los títulos de la barra lateral sean del color deseado */
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] h2 {
    color: #E2E2E2 !important;
}

/* 4. ESTILO DE WIDGETS (Cajas de entrada) - Mantenemos el color del sidebar */
.st-emotion-cache-1jm6g9 .st-emotion-cache-1g6x8q { 
    background-color: #6E7E85 !important; /* Slate gray (Fondo del Sidebar) */
    border: 1px solid #B7CECE; 
}
.st-emotion-cache-1jm6g9 .st-emotion-cache-1g6x8q input, 
.st-emotion-cache-1jm6g9 .st-emotion-cache-1g6x8q div[data-testid="stSelectbox"] div {
    color: #E2E2E2 !important; 
}

/* 5. ARREGLO DE RADIO BUTTONS (EL PROBLEMA PRINCIPAL) */
/* 5a. Estilo del texto de la opción (QUITAR RESALTADO NEGRO) */
div[data-testid="stRadio"] label > div > div:nth-child(2) {
    color: #E2E2E2 !important; /* Asegura que la palabra sea Platinum */
    text-shadow: none !important; /* Elimina cualquier sombra o resaltado negro */
}
/* 5b. Estilo de los círculos */
div[data-testid="stRadio"] label > div > div:nth-child(1) {
    border-color: #B7CECE !important; /* Borde del círculo */
    /* background-color: #1C0F13 !important; /* Interior del círculo (Fondo Principal) */
}


/* 6. Título Principal en el cuerpo de la página */
.css-1y4p8pa { 
    max-width: 800px; 
    padding-top: 30px;
}

/* 7. Acorde de Color (Ash Gray) */
h1 {
    color: #E2E2E2; 
    border-bottom: 2px solid #B7CECE;
    font-size: 2.2rem;
}

/* 8. Botones (Acción Principal) */
div.stButton > button {
    background-color: #BBBAC6; 
    color: #1C0F13 !important; 
    border-radius: 8px;
    padding: 10px 20px;
    transition-duration: 0.3s;
    border: none;
}
div.stButton > button:hover {
    background-color: #B7CECE; 
    color: #1C0F13 !important;
}

/* 9. Contenedor de Valor Clave (Predicción) */
.big-font {
    font-size: 3rem !important; 
    font-weight: bold;
    color: #BBBAC6; 
    margin-top: 20px;
    margin-bottom: 30px;
}

/* 10. st.success / st.info */
div[data-testid="stSuccess"] {
    background-color: rgba(183, 206, 206, 0.15); 
    border-left: 5px solid #BBBAC6; 
    color: #E2E2E2 !important;
}
div[data-testid="stInfo"] {
    background-color: rgba(110, 126, 133, 0.3); 
    border-left: 5px solid #6E7E85; 
    color: #E2E2E2 !important;
}

</style>
"""

# Aplicar CSS personalizado al inicio de la aplicación
st.markdown(custom_css, unsafe_allow_html=True)


# --- Carga del Modelo y Función de Predicción (Simulación) ---
modelo = None 

def predecir_clasificacion(datos_cliente):
    if datos_cliente['Tipo_Producto_num'] == 2 and datos_cliente['Ingreso_Anual'] > 75000:
        clase_predicha = 1 
        probabilidades = [0.10, 0.90]
        mensaje_clase = "PREMIUM / Alto Valor"
    else:
        clase_predicha = 0 
        probabilidades = [0.80, 0.20]
        mensaje_clase = "ESTÁNDAR / Básico"
        
    return clase_predicha, probabilidades, mensaje_clase

# --- Configuración de la Interfaz ---
st.set_page_config(
    page_title="Clasificación de Clientes",
    layout="wide" 
)


# =================================================================
# 1. BARRA LATERAL (Filtros de Entrada)
# =================================================================
st.sidebar.title("Filtros de Cliente")
st.sidebar.markdown("---")

with st.sidebar.form("formulario_cliente_sidebar"):
    st.sidebar.subheader("Características del Cliente")
    
    # Edad 
    edad_rango = st.slider(
        "Edad del Cliente (años)", 
        min_value=18, max_value=80, 
        value=(30, 50), 
        help="Arrastra los puntos para seleccionar el rango de edad."
    )
    
    # Ingreso Anual 
    ingreso = st.number_input(
        "Ingreso Anual (€)", 
        min_value=0, 
        value=50000, 
        step=5000, 
        help="Introduce el ingreso anual del cliente."
    )

    st.markdown("---")
    st.sidebar.subheader("Segmentación")
    
    # Tipo de Producto 
    tipo_producto = st.selectbox(
        "Tipo de Producto", 
        ['Básico', 'Premium', 'VIP'], 
        help="Nivel de producto que usa el cliente."
    )
    
    # Antigüedad 
    st.sidebar.write("Antigüedad")
    antiguedad = st.radio(
        "Antigüedad", 
        ['Menos de 1 año', '1-5 años', 'Más de 5 años'], 
        label_visibility="collapsed"
    )

    # Botón para Realizar Predicción (dentro del formulario)
    st.markdown("---")
    submit_button = st.form_submit_button("Realizar Predicción")


# =================================================================
# 2. CUERPO PRINCIPAL (Resultados y Predicción)
# =================================================================

st.title("Sistema Predictor de Clasificación")
st.markdown("Estima el perfil de valor de un cliente usando sus características.")
st.markdown("---")

if submit_button:
    
    # 1. Preparar datos
    tipo_producto_map = {'Básico': 0, 'Premium': 1, 'VIP': 2}
    
    # Tomamos la edad media del rango para la predicción
    edad_promedio = (edad_rango[0] + edad_rango[1]) / 2 
    
    datos_entrada = {
        'Edad': int(edad_promedio),
        'Ingreso_Anual': ingreso,
        'Tipo_Producto_num': tipo_producto_map.get(tipo_producto)
    }

    # 2. Obtener la predicción
    clase_predicha, probabilidades, etiqueta_clase = predecir_clasificacion(datos_entrada)
    
    # 3. Mostrar el resultado principal 
    
    col_prediccion, col_espacio = st.columns([1, 2])
    
    with col_prediccion:
        st.subheader("Clase Predicha")
        st.markdown(f'<p class="big-font">{etiqueta_clase}</p>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.subheader("Detalle y Confianza del Modelo")

    # 4. Mostrar probabilidades como métricas
    col_clase_0, col_clase_1 = st.columns(2)
    
    with col_clase_0:
        st.metric(
            label="Probabilidad de ser Estándar", 
            value=f"{probabilidades[0] * 100:.1f}%",
            delta_color="off"
        )
        st.progress(probabilidades[0])

    with col_clase_1:
        st.metric(
            label="Probabilidad de ser Premium / Alto Valor", 
            value=f"{probabilidades[1] * 100:.1f}%",
            delta_color="off"
        )
        st.progress(probabilidades[1])

    # 5. Recomendación
    st.markdown("---")
    if clase_predicha == 1:
        st.success(f"**Recomendación:** Cliente de alto valor. Centrar la estrategia en la fidelización y programas exclusivos.")
    else:
        st.info(f"**Recomendación:** Cliente estándar. Enfocarse en el up-selling de productos clave y retención activa.")

else:
    # Mensaje inicial antes de la primera predicción
    st.info("Introduce los datos del cliente en la barra lateral para realizar la predicción.")