import sqlite3
import pandas as pd
from pathlib import Path

# Para archivos .py - usa la ubicación del script
script_dir = Path(__file__).parent

# Como el script está en data/processed/, subimos al directorio raíz del proyecto
base_dir = script_dir.parent.parent

# Definir rutas
csv_path = base_dir / "data" / "raw" / "airline_passenger_satisfaction.csv"
db_path = base_dir / "data" / "processed" / "airline_passenger_satisfaction.db"

# Verificar que el CSV existe
if not csv_path.exists():
    print(f" Error: No se encuentra el archivo CSV en: {csv_path}")
    print(f" Directorio actual: {base_dir}")
    exit()

# Crear carpeta para la base de datos si no existe
db_path.parent.mkdir(parents=True, exist_ok=True)

try:
    # Conectar a la base de datos
    conn = sqlite3.connect(db_path)
    
    # Leer CSV
    print(" Leyendo CSV")
    df = pd.read_csv(csv_path)
    
    # Eliminar columna Unnamed: 0 si existe
    if 'Unnamed: 0' in df.columns:
        df = df.drop(columns=['Unnamed: 0'])
    
    # Renombrar columnas problemáticas (espacios y caracteres especiales)
    df = df.rename(columns={
        'id': 'Passenger_ID',
        'Customer Type': 'Customer_Type',
        'Type of Travel': 'Type_of_Travel',
        'Flight Distance': 'Flight_Distance',
        'Inflight wifi service': 'Inflight_wifi_service',
        'Departure/Arrival time convenient': 'Departure_Arrival_time_convenient',
        'Ease of Online booking': 'Ease_of_Online_booking',
        'Gate location': 'Gate_location',
        'Food and drink': 'Food_and_drink',
        'Online boarding': 'Online_boarding',
        'Seat comfort': 'Seat_comfort',
        'Inflight entertainment': 'Inflight_entertainment',
        'On-board service': 'On_board_service',
        'Leg room service': 'Leg_room_service',
        'Baggage handling': 'Baggage_handling',
        'Checkin service': 'Checkin_service',
        'Inflight service': 'Inflight_service',
        'Departure Delay in Minutes': 'Departure_Delay_in_Minutes',
        'Arrival Delay in Minutes': 'Arrival_Delay_in_Minutes',
        'satisfaction': 'Satisfaction'
    })
    
    # Crear tabla en SQLite
    print(" Creando tabla en SQLite")
    df.to_sql("airline_passenger_satisfaction", conn, if_exists="replace", index=False)
    
    # Verificar la creación
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM airline_passenger_satisfaction")
    count = cursor.fetchone()[0]
    
    conn.close()
    
    print("\n CSV importado correctamente")
    print(f"Total de registros: {count}")
    print(f"Base de datos creada en: {db_path.absolute()}")
    print(f"Tabla: airline_passenger_satisfaction")
    
except FileNotFoundError:
    print(f"Error: No se encuentra el archivo CSV")
    print(f"Ruta buscada: {csv_path}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()