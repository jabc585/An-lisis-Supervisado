import sqlite3
import pandas as pd
from pathlib import Path
import logging
import hashlib
import os
import sys
from dotenv import load_dotenv



# Cargar variables de entorno
load_dotenv()

# Configurar logging de seguridad
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
security_logger = logging.getLogger("security.sql_creator")

# Para archivos .py - usa la ubicación del script
script_dir = Path(__file__).parent

# Como el script está en data/processed/, subimos al directorio raíz del proyecto
base_dir = script_dir.parent.parent

# Funciones de seguridad
def validate_path(path: Path, base_dir: Path = base_dir) -> Path:
    """Valida que una ruta esté dentro del directorio base (previene path traversal)"""
    try:
        resolved_path = path.resolve()
        resolved_base = base_dir.resolve()
        if not str(resolved_path).startswith(str(resolved_base)):
            security_logger.error(f"Path traversal attempt detected: {path}")
            raise ValueError(f"Path no permitido: {path}")
        return resolved_path
    except Exception as e:
        security_logger.error(f"Error validando path: {e}")
        raise

def compute_file_hash(filepath: Path) -> str:
    """Calcula hash SHA256 para verificación de integridad"""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        security_logger.error(f"Error calculando hash: {e}")
        return ""

def verify_file_integrity(filepath: Path) -> bool:
    """Verifica existencia y permisos de archivo"""
    if not filepath.exists():
        security_logger.error(f"Archivo no encontrado: {filepath}")
        return False
    if not os.access(filepath, os.R_OK):
        security_logger.error(f"Sin permisos de lectura: {filepath}")
        return False
    file_hash = compute_file_hash(filepath)
    security_logger.info(f"Verificación - {filepath.name}: {file_hash[:16]}...")
    return True

# Definir rutas
csv_path = base_dir / "data" / "raw" / "airline_passenger_satisfaction.csv"
db_path = base_dir / "data" / "processed" / "airline_passenger_satisfaction.db"

security_logger.info("Iniciando SQL Creator con validaciones de seguridad")

# Validar rutas
try:
    validated_csv = validate_path(csv_path, base_dir)
    validated_db = validate_path(db_path, base_dir)
    security_logger.info(f"Rutas validadas: CSV y DB dentro del proyecto")
except ValueError as e:
    print(f"❌ Error de seguridad: Ruta no válida")
    security_logger.error(f"Validación de ruta falló: {e}")
    exit(1)

# Verificar que el CSV existe y es accesible
if not verify_file_integrity(validated_csv):
    print(f"❌ Error: No se encuentra o no es accesible el archivo CSV en: {validated_csv}")
    print(f"📁 Directorio actual: {base_dir}")
    security_logger.error(f"CSV no accesible: {validated_csv}")
    exit(1)

# Crear carpeta para la base de datos si no existe
db_path.parent.mkdir(parents=True, exist_ok=True)

try:
    # Crear DB temporal para escritura atómica y evitar conflictos con lectores
    tmp_db = validated_db.with_suffix('.tmp.db')
    if tmp_db.exists():
        try:
            tmp_db.unlink()
        except Exception:
            pass

    # Conectar a la base de datos temporal con timeout y PRAGMAs
    conn = sqlite3.connect(str(tmp_db), timeout=10.0)
    cur = conn.cursor()
    try:
        cur.execute("PRAGMA busy_timeout = 5000;")
        cur.execute("PRAGMA journal_mode = WAL;")
        cur.execute("PRAGMA synchronous = NORMAL;")
        conn.commit()
    except Exception:
        pass
    security_logger.info("Conexión a base de datos temporal establecida")

    # Leer CSV
    print("📖 Leyendo CSV")
    df = pd.read_csv(str(validated_csv))
    security_logger.info(f"CSV leído: {len(df)} registros")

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

    # Crear tabla en SQLite temporal
    print("💾 Creando tabla en SQLite (temporal)")
    df.to_sql("airline_passenger_satisfaction", conn, if_exists="replace", index=False)
    security_logger.info("Tabla creada exitosamente (temporal)")

    # Verificar la creación
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM airline_passenger_satisfaction")
    count = cursor.fetchone()[0]

    conn.close()

    # Reemplazo atómico del archivo final para evitar DROP con lectores activos
    try:
        import shutil, time
        # Asegurar directorio destino
        validated_db.parent.mkdir(parents=True, exist_ok=True)
        # Reemplazar archivo final
        shutil.move(str(tmp_db), str(validated_db))
    except Exception as e:
        security_logger.error(f"Fallo al reemplazar DB final: {e}")
        raise

    print("\n✅ CSV importado correctamente")
    print(f"📊 Total de registros: {count}")
    print(f"💾 Base de datos creada en: {validated_db.absolute()}")
    print(f"📋 Tabla: airline_passenger_satisfaction")
    security_logger.info(f"Proceso completado: {count} registros importados")

    # Verificar integridad de la base de datos creada
    db_hash = compute_file_hash(validated_db)
    security_logger.info(f"Hash de la base de datos: {db_hash[:32]}...")

except FileNotFoundError as e:
    print(f"❌ Error: No se encuentra el archivo CSV")
    print(f"🔍 Ruta buscada: {validated_csv}")
    security_logger.error(f"FileNotFoundError: {e}")
    exit(1)
except sqlite3.Error as e:
    print(f"❌ Error de base de datos: {e}")
    security_logger.error(f"Error de SQLite: {e}")
    exit(1)
except Exception as e:
    print(f"❌ Error inesperado: {e}")
    security_logger.error(f"Error no manejado: {e}")
    import traceback
    traceback.print_exc()
    exit(1)