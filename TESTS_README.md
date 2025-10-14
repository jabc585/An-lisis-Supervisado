# 🧪 Guía de Tests para el Backend

## 📋 Resumen de Tests Implementados

Hemos creado **3 tipos de tests** usando pytest y unittest.mock para cubrir todos los aspectos del backend:

### 1. 🔧 Tests de Variables (Mockeo Básico)
**Archivo**: `backend/tests/test_config_variables.py`
- Verifica que todas las variables de configuración estén definidas
- Valida tipos de datos y valores de las variables
- Mockea variables de entorno para probar overrides

### 2. 🔌 Tests de Conexiones a Endpoints (Mockeo)
**Archivo**: `backend/tests/test_endpoint_connections.py`
- Simula llamadas a endpoints sin peticiones reales
- Mockea modelos de ML y conexiones a base de datos
- Prueba respuestas de API sin depender de servicios externos

### 3. 🌐 Tests de Funcionalidad Web (Real)
**Archivo**: `backend/tests/test_web_functionality.py`
- Verifica que el backend responda correctamente a peticiones HTTP reales
- Prueba todos los endpoints con FastAPI TestClient
- Incluye tests de seguridad y rendimiento

## Cómo Ejecutar los Tests

### Prerequisitos
```bash
# Recomendado: ejecutar desde la raíz del repo con Python 3.11
pip install -r requirements.txt

# requirements.txt ya incluye pytest, pytest-asyncio, pytest-cov, httpx, etc.
```

### Ejecutar Tests Individuales

```bash
# Test de variables
pytest backend/tests/test_config_variables.py -v

# Test de conexiones mockeadas
pytest backend/tests/test_endpoint_connections.py -v

# Test de funcionalidad web real
pytest backend/tests/test_web_functionality.py -v
```

Alternativa con Docker Compose (si prefieres entorno aislado):
```bash
docker-compose run --rm pipeline pytest -q backend/tests/test_web_functionality.py
```

### Ejecutar Todos los Tests
```bash
# Todos los tests del backend
pytest backend/tests/ -v

# Todos los tests del proyecto
pytest -v

# Con coverage (si tienes pytest-cov instalado)
pytest backend/tests/ --cov=backend --cov-report=html
```

Con Docker Compose:
```bash
docker-compose run --rm pipeline pytest -q backend/tests/
```

### Ejecutar por Categorías
```bash
# Solo tests de mockeo
pytest -k "mock" -v

# Solo tests de endpoints
pytest -k "endpoint" -v

# Solo tests de funcionalidad web
pytest -k "web" -v
```

## Resultados Esperados

### Tests que SIEMPRE deben pasar:
- **Variables**: Configuración básica está definida
- **Endpoints Mock**: Simulaciones funcionan correctamente
- **Web Basic**: Endpoints básicos responden (/, /health, /docs)

### Tests que pueden fallar (y es normal):
- **Predicciones**: Si no hay modelos ML cargados
- **Base de datos**: Si no existe el archivo de BD
- **Modelos específicos**: Si faltan archivos .pkl

## Interpretación de Resultados

### Resultado Típico Exitoso:
```
========================= test session starts =========================
backend/tests/test_config_variables.py::TestConfigVariables::test_app_basic_variables_exist PASSED
backend/tests/test_config_variables.py::TestConfigVariables::test_path_variables_exist PASSED
...
========================= X passed, Y warnings in Z.Zs =========================
```

### Fallos Comunes y Soluciones:

#### "Import could not be resolved"
```bash
# Solución: Instalar dependencias (desde raíz)
pip install -r requirements.txt
```

#### "No module named 'backend'"
```bash
# Solución: Ejecutar desde directorio raíz del proyecto
cd /path/to/project-ai-clasificacion_G2
pytest backend/tests/
```

#### Tests de predicción fallan
```bash
# Normal si no hay modelos entrenados
# Los tests verifican que la API maneja bien la ausencia de modelos
```

## 🛠️ Personalización de Tests

### Añadir nuevos tests:
1. Crear archivo `test_nueva_funcionalidad.py` en `backend/tests/`
2. Seguir convención de nombres: `test_*` para funciones
3. Usar fixtures en `conftest.py` para configuración común

### Configurar mocks:
```python
from unittest.mock import patch, MagicMock

@patch('backend.app.main.satisfaction_model')
def test_mi_funcionalidad(mock_model):
    mock_model.predict.return_value = {"resultado": "mockeado"}
    # Tu test aquí
```

## 📈 Métricas de Tests

Para obtener coverage:
```bash
pip install pytest-cov
pytest backend/tests/ --cov=backend --cov-report=html
# Ver resultados en htmlcov/index.html
```

## 🔒 Tests de Seguridad Existentes

Ya tienes tests de seguridad en:
- `test/test_security.py` - Tests del pipeline principal
- `test/verify_security.py` - Verificación rápida

Los nuevos tests web incluyen verificaciones adicionales de seguridad.

## 🎯 Próximos Pasos

1. **Ejecutar tests**: Usar los comandos de arriba
2. **Revisar fallos**: Usar la guía de interpretación
3. **Añadir más tests**: Seguir los patrones establecidos
4. **Integrar CI/CD**: Añadir tests a pipeline de deploy

## 💡 Tips Importantes

- Los tests de mockeo no necesitan servicios reales corriendo
- Los tests web sí inician el servidor FastAPI internamente
- Usar `-v` para ver salida detallada
- Usar `-s` para ver prints durante los tests
- Los tests están diseñados para ser independientes entre sí