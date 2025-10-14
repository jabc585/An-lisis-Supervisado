1→# 🐳 Docker - Airline Passenger Satisfaction
    2→
    3→Guía completa para ejecutar el proyecto usando Docker y Docker Compose.
    4→
    5→## 📋 Requisitos Previos
    6→
    7→- Docker Engine 20.10+
    8→- Docker Compose 2.0+
    9→- Al menos 4GB de RAM disponible
   10→- 10GB de espacio en disco
   11→
   12→## 🚀 Inicio Rápido
   13→
   14→### 1. Pipeline Completo (Recomendado)
   15→
   16→Ejecuta ETL + Backend API + Frontend UI todo en un solo comando:
   17→
   18→```bash
   19→# Construir y ejecutar (incluye ETL + API + UI)
   20→docker-compose --profile full up --build
   21→
   22→# O en modo detached (background)
   23→docker-compose --profile full up -d --build
   24→```
   25→
   26→Accede a:
   27→- 🎨 **Frontend (Streamlit)**: http://localhost:8501
   28→- 🚀 **Backend API**: http://localhost:8000
   29→- 📚 **API Docs**: http://localhost:8000/docs
   30→
   31→### 2. Detener Servicios
   32→
   33→```bash
   34→# Detener contenedores
   35→docker-compose down
   36→
   37→# Detener y eliminar volúmenes
   38→docker-compose down -v
   39→```
    40→
    41→### 3. (Opcional) Usar el helper script
    42→
    43→Si prefieres, puedes usar `docker-helper.sh` para simplificar comandos:
    44→
    45→```bash
    46→# Pipeline completo (equivalente a --profile full up --build)
    47→./docker-helper.sh full
    48→
    49→# Otros atajos
    50→./docker-helper.sh etl
    51→./docker-helper.sh api
    52→./docker-helper.sh ui
    53→./docker-helper.sh eda
    54→./docker-helper.sh train
    55→```
    41→## 🎯 Perfiles de Ejecución
    42→
    43→Docker Compose incluye varios perfiles para ejecutar servicios específicos:
    44→
    45→### Perfil: Pipeline Completo (profile: full)
    46→
    47→```bash
    48→docker-compose --profile full up --build
    49→```
    50→
    51→Ejecuta en orden:
    52→1. ✅ ETL (procesa datos)
    53→2. ✅ SQL Creator (crea base de datos)
    54→3. ✅ Backend API (puerto 8000)
    55→4. ✅ Frontend UI (puerto 8501)
```

Ejecuta solo el procesamiento de datos (ETL notebook + SQL creator).

### Perfil: Solo Backend API

```bash
# API depende de ETL. O bien ejecuta ambos perfiles:
docker-compose --profile api --profile etl up api

# O ejecuta el pipeline completo:
docker-compose --profile full up api
```

Inicia solo el servidor FastAPI. Si los datos no existen aún, ejecuta ETL primero:
```bash
docker-compose --profile etl run --rm etl
```

### Perfil: Solo Frontend UI

```bash
docker-compose --profile ui up ui
```

Inicia solo la interfaz Streamlit (requiere API y datos).

### Perfil: Jupyter Lab (EDA)

```bash
docker-compose --profile eda up eda
```

Inicia Jupyter Lab para análisis exploratorio en http://localhost:8888

### Perfil: Entrenamiento de Modelos

```bash
docker-compose --profile train run --rm train
```

Ejecuta los notebooks de entrenamiento de modelos.

## ⚙️ Configuración

### Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
# API Configuration
API_PORT=8000
HOST=0.0.0.0
PORT=8000

# UI Configuration
UI_PORT=8501

# Database
DB_PATH=/app/data/processed/airline_passenger_satisfaction.db

# Jupyter
EDA_PORT=8888

# App Info
APP_NAME=Airline Satisfaction API
VERSION=1.0.0
```

### Puertos Personalizados

```bash
# Cambiar puertos en el comando
API_PORT=9000 UI_PORT=9501 docker-compose up
```

## 🔧 Comandos Útiles

### Ver Logs

```bash
# Todos los servicios
docker-compose logs -f

# Servicio específico
docker-compose logs -f pipeline
docker-compose logs -f api
docker-compose logs -f ui
```

### Reconstruir Imagen

```bash
# Forzar rebuild sin caché (útil tras cambios en requirements.txt)
docker-compose build --no-cache

# Rebuild de servicio específico
docker-compose build api
docker-compose build ui
```

### Ejecutar Comandos Dentro del Contenedor

```bash
# Abrir shell interactivo
docker-compose exec pipeline bash

# Ejecutar comando específico
docker-compose exec pipeline python -c "import pandas as pd; print(pd.__version__)"

# Verificar instalación de plotly en API o UI
docker-compose --profile api --profile etl run --rm api \
  python -c "import plotly,sys; print('plotly', plotly.__version__, 'python', sys.version)"
docker-compose run --rm ui \
  python -c "import plotly,sys; print('plotly', plotly.__version__, 'python', sys.version)"
```

### Limpiar Todo

```bash
# Eliminar contenedores, redes, volúmenes e imágenes
docker-compose down -v --rmi all

# Limpiar sistema Docker completo (¡cuidado!)
docker system prune -a --volumes
```

## 📊 Flujo de Trabajo Típico

### Desarrollo Completo

```bash
# 1. Primera vez: construir y ejecutar pipeline completo
docker-compose up --build

# 2. Verificar que todo funciona
# - Frontend: http://localhost:8501
# - API: http://localhost:8000/docs

# 3. Para hacer cambios, detener y reconstruir
docker-compose down
docker-compose up --build
```

### Solo Análisis de Datos (EDA)

```bash
# 1. Ejecutar ETL
docker-compose --profile etl run --rm etl

# 2. Abrir Jupyter Lab
docker-compose --profile eda up eda

# 3. Acceder a http://localhost:8888
```

### Solo API (para testing)

```bash
# 1. Asegurar que los datos existen
docker-compose --profile etl run --rm etl

# 2. Iniciar API (incluye perfil etl si api depende de etl)
docker-compose --profile api --profile etl up api

# 3. Probar en http://localhost:8000/docs
```

### Entrenar Nuevos Modelos

```bash
# 1. Ejecutar notebooks de entrenamiento
docker-compose --profile train run --rm train

# 2. Los modelos se guardan en ./models/
```

## 🐛 Troubleshooting

### Error: "Port already in use"

```bash
# Ver qué proceso usa el puerto
lsof -i :8000
lsof -i :8501

# Cambiar puerto en docker-compose
API_PORT=9000 docker-compose up
```

### Error: "Database not found"

```bash
# Ejecutar ETL manualmente
docker-compose --profile etl run --rm etl

# Verificar que se creó la base de datos
ls -la data/processed/
```

### Error: "Module not found"

```bash
# Reconstruir imagen sin caché
docker-compose build --no-cache

# Verificar que requirements se instalaron
docker-compose run --rm pipeline pip list

# Verificar módulos críticos en API/UI
docker-compose --profile api --profile etl run --rm api \
  python -c "import plotly,fastapi,streamlit,pandas,numpy,sklearn,xgboost; print('OK')"
docker-compose run --rm ui \
  python -c "import plotly,streamlit; print('OK')"
```

### Error: "Permission denied"

```bash
# En Linux/Mac, dar permisos a directorios
chmod -R 755 data/ models/ notebooks/

# O ejecutar con tu usuario
docker-compose run --user $(id -u):$(id -g) pipeline
```

### Los cambios no se reflejan

```bash
# Asegúrate de que los volúmenes están montados correctamente
docker-compose down -v
docker-compose up --build

# Si cambiaste requirements.txt, usa rebuild sin caché
docker-compose build --no-cache && docker-compose up
```

## 📦 Estructura de Volúmenes

```
./                    # Código fuente (montado)
├── models/           # Modelos entrenados (persistente)
├── data/             # Datos procesados (persistente)
└── notebooks/        # Notebooks (montado)
```

Los volúmenes permiten:
- ✅ Persistencia de datos entre reinicios
- ✅ Editar código sin reconstruir
- ✅ Acceder a archivos desde host y contenedor

## 🔐 Seguridad

Para producción, considera:

1. **No usar token vacío en Jupyter**
2. **Configurar CORS en FastAPI**
3. **Usar secretos para variables sensibles**
4. **Ejecutar como usuario no-root**
5. **Limitar recursos del contenedor**

Ejemplo con límites:

```yaml
services:
  pipeline:
    # ... resto de config
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

## 📝 Notas Adicionales

- El primer build puede tardar 5-10 minutos
- Los logs se guardan en los contenedores
- Los modelos entrenados persisten en `./models/`
- La base de datos se crea en `./data/processed/`

## 🆘 Soporte

Si encuentras problemas:

1. Revisa los logs: `docker-compose logs -f`
2. Verifica el estado: `docker-compose ps`
3. Prueba rebuild: `docker-compose build --no-cache`
4. Consulta la documentación oficial de Docker

---

**¡Listo para despegar! ✈️**