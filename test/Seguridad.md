# 🔒 Guía de Seguridad - Pipeline de IA

## Resumen de Mejoras Implementadas

Este documento describe todas las medidas de ciberseguridad implementadas en `run_pipeline.py` y cómo utilizarlas correctamente.

---

## 🛡️ Medidas de Seguridad Implementadas

### 1. **Validación de Rutas (Path Traversal Protection)**

**Función:** `validate_path()`

**Protección:** Previene ataques de path traversal que podrían permitir acceso a archivos fuera del directorio del proyecto.

### 2. **Sanitización de Variables de Entorno**

**Función:** `validate_host()`, `validate_port()`, `sanitize_environment_vars()`

**Protección:** Valida que las variables de entorno cumplan con reglas estrictas.

**Whitelists configuradas:**
- **Hosts permitidos:** `127.0.0.1`, `localhost`, `0.0.0.0`
- **Rango de puertos:** `8000-8999`


### 3. **Verificación de Integridad de Archivos**

**Función:** `verify_file_integrity()`, `compute_file_hash()`

**Protección:** Verifica que los archivos existan, sean legibles y calcula su hash SHA256 para auditoría.

**Características:**
- Verifica existencia del archivo
- Comprueba permisos de lectura
- Calcula hash SHA256 para trazabilidad
- Registra todos los hashes en logs de seguridad


### 4. **Timeouts en Ejecuciones**

**Variables configurables:**
- `MAX_NOTEBOOK_EXECUTION_TIME` (default: 300s)
- `MAX_SCRIPT_EXECUTION_TIME` (default: 180s)

**Protección:** Previene ejecuciones infinitas que podrían consumir recursos del sistema.


### 5. **Logging de Seguridad**

**Archivo:** `pipeline_security.log`

**Registra:**
- Intentos de path traversal
- Valores de host/puerto rechazados
- Hashes de archivos ejecutados
- Errores de validación
- Inicios y finalizaciones de procesos

```python
# Ejemplo de log
2025-10-11 22:50:15 - security - INFO - Verificación de integridad - ETL.ipynb: a3f2e1b4c5d6e7f8...
2025-10-11 22:50:20 - security - INFO - Notebook ejecutado correctamente
```

---

### 6. **Configuración Segura de Servicios Web**

#### Backend (FastAPI)
- **Desarrollo:** `--reload` activado
- **Producción:** 
  - Multiple workers (2)
  - Limit concurrency (100)
  - Sin auto-reload

#### Frontend (Streamlit)
- **Protección XSRF:** Activada
- **CORS:** Desactivado en desarrollo
- **Host adaptativo:** `127.0.0.1` en producción, `0.0.0.0` en desarrollo

---

### 7. **Modo Desarrollo vs Producción**

**Variable:** `ENV=development` o `ENV=production`

#### Modo Desarrollo
- Hosts más permisivos (`0.0.0.0`)
- Auto-reload activado
- Logs más verbosos

#### Modo Producción
- Hosts restringidos (`127.0.0.1`)
- Workers múltiples
- Límites de concurrencia
- Advertencias sobre configuraciones inseguras

---

## 📝 Configuración Recomendada

### Paso 1: Crear archivo `.env`

```bash
cp .env.example .env
```

### Paso 2: Configurar variables según entorno

**Para Desarrollo:**
```bash
ENV=development
HOST=127.0.0.1
PORT=8000
UI_PORT=8501
DEV_MODE=true
LOG_LEVEL=DEBUG
ENABLE_SECURITY_LOGS=true
MAX_NOTEBOOK_EXECUTION_TIME=300
MAX_SCRIPT_EXECUTION_TIME=180
```

**Para Producción:**
```bash
ENV=production
HOST=127.0.0.1
PORT=8000
UI_PORT=8501
DEV_MODE=false
LOG_LEVEL=INFO
ENABLE_SECURITY_LOGS=true
MAX_NOTEBOOK_EXECUTION_TIME=600
MAX_SCRIPT_EXECUTION_TIME=300
```

---

## 🚨 Advertencias de Seguridad

### ⚠️ Binding a 0.0.0.0

Si configuras `HOST=0.0.0.0`, el pipeline te advertirá:

```
[ADVERTENCIA] Backend expuesto en todas las interfaces de red
```

**Recomendaciones:**
- En producción: usar `127.0.0.1` o una IP específica
- Con firewall: configurar reglas de acceso estrictas
- Con proxy reverso: usar nginx o similar como capa de seguridad

### ⚠️ Archivos No Verificables

Si un archivo no puede verificarse:

```
[ERROR] No se encontró o no es accesible el notebook: /path/to/file
```

**Causas comunes:**
- Archivo no existe
- Sin permisos de lectura
- Path fuera del directorio del proyecto

---

## 📊 Auditoría y Logs

### Archivos de Log

1. **`pipeline_security.log`**: Logs de seguridad detallados
2. **Console output**: Información de ejecución en tiempo real

### Revisar Logs de Seguridad

```bash
# Ver últimas 50 líneas
tail -n 50 pipeline_security.log

# Buscar advertencias
grep "WARNING" pipeline_security.log

# Buscar errores
grep "ERROR" pipeline_security.log

# Buscar intentos de path traversal
grep "Path traversal" pipeline_security.log
```

---

## 🔐 Mejores Prácticas

### 1. Gestión de Secretos
- **NO** hardcodear API keys en el código
- Usar variables de entorno para secretos
- Agregar `.env` al `.gitignore`
- Usar gestores de secretos en producción (AWS Secrets Manager, Azure Key Vault, etc.)

### 2. Actualizaciones de Dependencias
```bash
# Revisar vulnerabilidades
pip list --outdated

# Actualizar dependencias
pip install --upgrade -r requirements.txt
```

### 3. Permisos de Archivos
```bash
# Linux/Mac: Restringir permisos de archivos sensibles
chmod 600 .env
chmod 700 run_pipeline.py
```

### 4. Network Security
- Usar firewall para restringir acceso
- Implementar rate limiting en producción
- Considerar autenticación para APIs públicas

---

## 🧪 Testing de Seguridad

### Test 1: Path Traversal
```python
# Esto debe fallar con error de seguridad
validate_path(Path("../../etc/passwd"))
```

### Test 2: Puerto Inválido
```python
# Debe usar puerto por defecto 8000
validate_port("9999")  # Fuera de rango
validate_port("abc")   # Inválido
```

### Test 3: Host No Permitido
```python
# Debe usar 127.0.0.1
validate_host("192.168.1.1")
```
---

## 🔄 Checklist de Seguridad Pre-Deploy

- [ ] Variables de entorno configuradas correctamente
- [ ] `.env` no está en el repositorio
- [ ] `ENV=production` configurado
- [ ] `HOST` no es `0.0.0.0` en producción
- [ ] Logs de seguridad habilitados
- [ ] Dependencias actualizadas
- [ ] Firewall configurado
- [ ] Backups configurados
- [ ] Monitoreo de logs activo

---

## 📚 Referencias Adicionales

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE-22: Path Traversal](https://cwe.mitre.org/data/definitions/22.html)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [Streamlit Security](https://docs.streamlit.io/knowledge-base/deploy/authentication-without-sso)

---

**Última actualización:** 11 de octubre, 2025  
**Versión del documento:** 1.0


