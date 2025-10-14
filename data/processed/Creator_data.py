import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
import random
import sqlite3
from pathlib import Path
import sys

warnings.filterwarnings('ignore')

# Asegurar salida UTF-8 en Windows para evitar UnicodeEncodeError con emojis
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

# Configuración profesional de visualización
PALETTE = ['#005f73', '#0a9396', '#94d2bd', '#e9d8a6', '#ee9b00', '#ca6702']
plt.style.use('default')
sns.set_palette(PALETTE)
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 12

def piecewise_random(n: int, rng: np.random.Generator, specs=None, weights=None) -> np.ndarray:
    """Genera una serie aleatoria por partes usando:
    - tramo 1: Normal (loc, scale)
    - tramo 2: Chi-cuadrado (df, scale)
    - tramo 3: Weibull discreta (shape a, scale)
    Cada muestra elige un tramo según `weights` y se muestrea del tramo elegido.
    El tramo 3 se discretiza con `np.rint` y se asegura no negativo.
    """
    if specs is None:
        specs = [
            {"name": "normal", "loc": 1000.0, "scale": 300.0},
            {"name": "chisquare", "df": 4.0, "scale": 200.0},
            {"name": "weibull_discrete", "a": 1.5, "scale": 150.0},
        ]
    if weights is None:
        weights = [4/9, 7/18, 1/6 ]

    seg = rng.choice(len(specs), size=n, p=weights)
    out = np.empty(n, dtype=float)

    for i, sp in enumerate(specs):
        mask = seg == i
        if not np.any(mask):
            continue
        if sp["name"] == "normal":
            loc = float(sp.get("loc", 0.0))
            scale = float(sp.get("scale", 1.0))
            out[mask] = rng.normal(loc, scale, mask.sum())
        elif sp["name"] == "chisquare":
            df = float(sp.get("df", 2.0))
            scale = float(sp.get("scale", 1.0))
            out[mask] = rng.chisquare(df, mask.sum()) * scale
        elif sp["name"] == "weibull_discrete":
            a = float(sp.get("a", 1.5))
            scale = float(sp.get("scale", 1.0))
            vals = rng.weibull(a, mask.sum()) * scale
            # Discretizar asegurando no-negativo
            out[mask] = np.clip(np.rint(vals), 0, None)
        else:
            # fallback: normal estándar
            out[mask] = rng.normal(0.0, 1.0, mask.sum())
    return out

def generate_enhanced_synthetic_airline_data(n_samples=500):
    """
    Dataset sintético mejorado combinando las mejores características de ambas técnicas
    """
    np.random.seed(42)
    random.seed(42)
    rng = np.random.default_rng(42)
    
    # 1. Datos demográficos con distribuciones mejoradas
    # Generar IDs únicos de 8 dígitos de manera segura sin dependencias externas
    # Usamos un rango amplio y muestreo sin reemplazo para garantizar unicidad
    passenger_ids = rng.choice(np.arange(10_000_000, 100_000_000), size=n_samples, replace=False).tolist()

    # Edad por tramos (Normal, Chi2, Weibull discreta) aproximando media~39, std~15, rango [7,85]
    ages_piece = piecewise_random(
        n_samples,
        rng,
        specs=[
            {"name": "normal", "loc": 39.5, "scale": 13.0},
            {"name": "chisquare", "df": 8.0, "scale": 5.5},
            {"name": "weibull_discrete", "a": 2.0, "scale": 22.0},
        ],
        weights=[0.6, 0.2, 0.2],
    )
    ages_clip = np.clip(ages_piece, 7, 85)
    ages = [int(x) for x in ages_clip]

    # Género con ~50.7% Female
    genders = np.random.choice(['Male', 'Female'], n_samples, p=[0.493, 0.507])

    # Customer_Type con ~81.7% Loyal
    customer_types = np.random.choice(['Loyal Customer', 'disloyal Customer'], n_samples, p=[0.817, 0.183]).tolist()

    # Tipo de viaje con ~69% Business travel
    travel_types = np.random.choice(['Business travel', 'Personal Travel'], n_samples, p=[0.69, 0.31]).tolist()

    # Clase con ~47.8% Business, resto distribuido Eco/Eco Plus
    classes = np.random.choice(['Business', 'Eco', 'Eco Plus'], n_samples, p=[0.478, 0.40, 0.122]).tolist()

    # 3. Distancia de vuelo: piecewise para aproximar media~1189, std~997, rango [31,4983]
    flight_distances = piecewise_random(
        n_samples,
        rng,
        specs=[
            {"name": "normal", "loc": 900.0, "scale": 600.0},
            {"name": "chisquare", "df": 4.0, "scale": 300.0},
            {"name": "weibull_discrete", "a": 1.6, "scale": 900.0},
        ],
        weights=[0.5, 0.25, 0.25],
    )
    flight_distances = np.clip(flight_distances, 31, 4983)
    
    # Clase y tipo de viaje con relaciones realistas
    classes = []
    travel_types = []
    for i in range(n_samples):
        if customer_types[i] == 'Loyal Customer':
            if random.random() < 0.6:  # Clientes leales tienden a viajar por negocios
                travel_types.append('Business travel')
                classes.append(np.random.choice(['Business', 'Eco', 'Eco Plus'], 
                                              p=[0.6, 0.3, 0.1]))
            else:
                travel_types.append('Personal Travel')
                classes.append(np.random.choice(['Business', 'Eco', 'Eco Plus'], 
                                              p=[0.2, 0.7, 0.1]))
        else:  # Clientes no leales
            travel_types.append('Personal Travel')
            classes.append(np.random.choice(['Business', 'Eco', 'Eco Plus'], 
                                          p=[0.1, 0.8, 0.1]))
    
    # 4. Servicios con sistema de calificación mejorado
    services = [
        'Inflight_wifi_service', 'Departure_Arrival_time_convenient', 'Ease_of_Online_booking',
        'Gate_location', 'Food_and_drink', 'Online_boarding', 'Seat_comfort',
        'Inflight_entertainment', 'On_board_service', 'Leg_room_service',
        'Baggage_handling', 'Checkin_service', 'Inflight_service', 'Cleanliness'
    ]
    
    service_data = {}
    
    # Variable latente de calidad general del servicio (piecewise para mayor variabilidad controlada)
    service_quality = piecewise_random(
        n_samples,
        rng,
        specs=[
            {"name": "normal", "loc": 0.0, "scale": 1.0},
            {"name": "chisquare", "df": 2.5, "scale": 0.5},
            {"name": "weibull_discrete", "a": 1.7, "scale": 1.0},
        ],
        weights=[0.6, 0.25, 0.15],
    )
    
    for service in services:
        ratings = []
        # Base por tramos para todo el servicio, más correlación con service_quality
        base_piece = piecewise_random(
            n_samples,
            rng,
            specs=[
                {"name": "normal", "loc": 3.5, "scale": 0.8},
                {"name": "chisquare", "df": 2.0, "scale": 0.6},
                {"name": "weibull_discrete", "a": 1.6, "scale": 1.0},
            ],
            weights=[0.5, 0.3, 0.2],
        )
        for i in range(n_samples):
            # Base rating con correlación de calidad + tramo
            base_rating = base_piece[i] + 0.4 * service_quality[i]
            
            # Mejores calificaciones para Business Class
            if classes[i] == 'Business':
                base_rating += 0.7
            elif classes[i] == 'Eco Plus':
                base_rating += 0.3
            
            # Clientes leales califican mejor
            if customer_types[i] == 'Loyal Customer':
                base_rating += 0.3
            
            # Variaciones específicas por servicio
            sl = service.lower()
            if 'wifi' in sl:
                base_rating += rng.normal(-0.1, 0.3)  # WiFi suele tener peores ratings
            elif 'food' in sl:
                base_rating += rng.normal(0.2, 0.4)
            elif 'seat' in sl or 'comfort' in sl:
                base_rating += rng.normal(0.3, 0.3)
            
            rating = max(0, min(5, int(round(base_rating))))
            ratings.append(rating)
        
        service_data[service] = ratings
    
    # 5. Retrasos por tramos (aprox. media ~15, colas largas hasta ~1600)
    departure_delays = piecewise_random(
        n_samples,
        rng,
        specs=[
            {"name": "normal", "loc": 2.0, "scale": 4.0},            # puntuales/casi puntuales
            {"name": "chisquare", "df": 3.0, "scale": 6.0},          # leves/moderados
            {"name": "weibull_discrete", "a": 1.2, "scale": 25.0},  # cola pesada discreta
        ],
        weights=[0.6, 0.25, 0.15],
    )
    departure_delays = np.clip(departure_delays, 0, 1600)
    # Arrival delay correlacionado con departure delay + ruido normal
    arrival_delays = departure_delays + rng.normal(3.0, 8.0, n_samples)
    arrival_delays = np.clip(arrival_delays, 0, 1600)
    
    # 6. Sistema de satisfacción mejorado
    satisfaction_scores = []
    for i in range(n_samples):
        score = 0
        
        # Factores de servicios (pesos diferentes)
        service_factors = {
            'Seat_comfort': 0.9,
            'Inflight_service': 0.8,
            'Cleanliness': 0.7,
            'Food_and_drink': 0.6,
            'Baggage_handling': 0.5,
            'Online_boarding': 0.4
        }
        
        for service, weight in service_factors.items():
            score += service_data[service][i] * weight
        
        # Penalización por retrasos (no lineal)
        if departure_delays[i] > 120:
            score -= 3.0
        elif departure_delays[i] > 60:
            score -= 1.5
        elif departure_delays[i] > 30:
            score -= 0.7
        
        # Bonus por características demográficas y de viaje
        if classes[i] == 'Business':
            score += 1.2
        elif classes[i] == 'Eco Plus':
            score += 0.4
        
        if customer_types[i] == 'Loyal Customer':
            score += 0.6
        
        if travel_types[i] == 'Business travel':
            score += 0.3
        
        satisfaction_scores.append(score)
    
    # Convertir scores a categorías con umbral por cuantil para aproximar 56.7% neutral
    cutoff = np.quantile(satisfaction_scores, 0.567)
    satisfaction = ['satisfied' if s > cutoff else 'neutral or dissatisfied' for s in satisfaction_scores]
    
    # 7. Crear DataFrame final
    df_final = pd.DataFrame({
        'Passenger_ID': passenger_ids,
        'Gender': genders,
        'Customer_Type': customer_types,
        'Age': ages,
        'Type_of_Travel': travel_types,
        'Class': classes,
        'Flight_Distance': flight_distances,
        **service_data,
        'Departure_Delay_in_Minutes': departure_delays,
        'Arrival_Delay_in_Minutes': arrival_delays,
        'Satisfaction': satisfaction
    })
    
    # 8. Introducir valores faltantes de manera realista
    # 3% en Arrival_Delay
    missing_arrival = np.random.random(n_samples) < 0.03
    df_final.loc[missing_arrival, 'Arrival_Delay_in_Minutes'] = np.nan
    
    # 2% en algunos servicios
    for service in ['Inflight_wifi_service', 'Food_and_drink']:
        missing_service = np.random.random(n_samples) < 0.02
        df_final.loc[missing_service, service] = np.nan
    
    return df_final

def load_and_combine_data():
    """
    Genera 50,000 datos sintéticos nuevos cada ejecución para agregar a la BD
    """
    # Definir base_dir como raíz del proyecto (2 niveles arriba de este archivo)
    base_dir = Path(__file__).resolve().parents[2]
    
    # Ruta de la base de datos
    processed_db_path = base_dir / "data" / "processed" / "airline_passenger_satisfaction_2.db"

    # Crear carpeta para la base de datos si no existe
    processed_db_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        # Generar 50,000 datos sintéticos nuevos
        print("[GEN] Generando 50,000 datos sintéticos nuevos...")
        df_synthetic = generate_enhanced_synthetic_airline_data(50000)
        print(f"[OK] Datos sintéticos generados: {df_synthetic.shape[0]} filas, {df_synthetic.shape[1]} columnas")
        
        return df_synthetic, processed_db_path
        
    except Exception as e:
        print(f"[ERROR] Error al generar datos sintéticos: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def save_data_to_sqlite(df, db_path):
    """Guarda el DataFrame en una base de datos SQLite (agregando datos si ya existe)"""
    try:
        # Conectar a la base de datos
        conn = sqlite3.connect(db_path)
        
        # Agregar datos a la tabla (append si existe, crear si no)
        print("[WRITE] Agregando datos a la base de datos SQLite...")
        df.to_sql("airline_passenger_satisfaction", conn, if_exists="append", index=False)
        
        # Verificar la creación
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM airline_passenger_satisfaction")
        count = cursor.fetchone()[0]
        
        # Obtener información de las columnas
        cursor.execute("PRAGMA table_info(airline_passenger_satisfaction)")
        columns_info = cursor.fetchall()
        
        conn.close()
        
        print("\n[OK] Base de datos SQLite creada correctamente")
        print(f"[COUNT] Total de registros: {count}")
        print(f"[PATH] Base de datos creada en: {db_path}")
        print(f"[TABLE] Tabla: airline_passenger_satisfaction")
        print(f"[COLUMNS] Columnas: {len(columns_info)}")
        
        # Mostrar nombres de columnas
        print("\nColumnas de la tabla:")
        for col in columns_info:
            print(f"  - {col[1]} ({col[2]})")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error al guardar en SQLite: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Función principal que ejecuta todo el proceso"""
    print("[START] Iniciando generación recurrente de 50,000 datos sintéticos...")
    print("[INFO] Cada ejecución agregará nuevos datos a la base existente\n")
    
    # Generar datos sintéticos
    df_new, db_path = load_and_combine_data()
    
    if df_new is not None and db_path is not None:
        # Guardar en SQLite (append)
        success = save_data_to_sqlite(df_new, db_path)
        
        if success:
            # Consultar total de registros en la BD
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM airline_passenger_satisfaction")
            total_count = cursor.fetchone()[0]
            conn.close()
            
            print("\n[DONE] Proceso completado exitosamente!")
            print(f"[STATS] Estadísticas de esta ejecución:")
            print(f"   - Nuevos registros agregados: {df_new.shape[0]}")
            print(f"   - Total de columnas: {df_new.shape[1]}")
            print(f"   - Valores nulos en nuevos datos: {df_new.isnull().sum().sum()}")
            print(f"   - Distribución de satisfacción (nuevos datos):")
            print(df_new['Satisfaction'].value_counts())
            print(f"\n[TOTAL] TOTAL ACUMULADO EN BD: {total_count} registros")
            print(f"[PATH] Ubicación: {db_path}")
        else:
            print("\n[ERROR] Error en el proceso de guardado en SQLite")
    else:
        print("\n[ERROR] No se pudieron generar los datos sintéticos")

if __name__ == "__main__":
    main()