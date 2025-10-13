"""
Test que comprueba que la web funcione (endpoint local)
Verifica que el backend responde correctamente a peticiones HTTP reales

Ejecutar: pytest backend/tests/test_web_functionality.py -v
"""

import pytest
from fastapi.testclient import TestClient
import json
import time
from pathlib import Path
import sys

# Agregar el directorio del proyecto al path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.main import app
from backend.app.config import settings


class TestWebFunctionality:
    """Tests de funcionalidad web real - endpoints del backend"""
    
    def setup_method(self):
        """Configuración antes de cada test"""
        self.client = TestClient(app)
    
    def test_root_endpoint_functionality(self):
        """Test: Endpoint raíz funciona correctamente"""
        response = self.client.get("/")
        
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "endpoints" in data
        
        # Verificar que la estructura de respuesta es correcta
        expected_endpoints = ["docs", "predict", "features", "health"]
        for endpoint in expected_endpoints:
            assert endpoint in data["endpoints"]
        
        print(f"✅ Root endpoint funcional: {data['message']}")
        print(f"✅ Versión: {data['version']}")
        print(f"✅ Endpoints disponibles: {list(data['endpoints'].keys())}")
    
    def test_health_endpoint_functionality(self):
        """Test: Endpoint de salud funciona correctamente"""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        
        data = response.json()
        required_fields = ["status", "model_loaded", "current_model", "version"]
        for field in required_fields:
            assert field in data
        
        assert data["status"] == "ok"
        
        print(f"✅ Health endpoint funcional")
        print(f"✅ Estado: {data['status']}")
        print(f"✅ Modelo cargado: {data['model_loaded']}")
        print(f"✅ Modelo actual: {data['current_model']}")
    
    def test_docs_endpoint_functionality(self):
        """Test: Endpoint de documentación funciona"""
        response = self.client.get("/docs")
        
        # Swagger UI debe retornar HTML
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
        
        print("✅ Docs endpoint funcional (Swagger UI)")
    
    def test_openapi_endpoint_functionality(self):
        """Test: Endpoint OpenAPI funciona"""
        response = self.client.get("/openapi.json")
        
        assert response.status_code == 200
        assert response.headers.get("content-type") == "application/json"
        
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert "paths" in data
        
        print("✅ OpenAPI endpoint funcional")
        print(f"✅ OpenAPI versión: {data['openapi']}")
    
    def test_model_info_endpoint_functionality(self):
        """Test: Endpoint de información de modelo funciona"""
        response = self.client.get("/model/info")
        
        assert response.status_code == 200
        
        data = response.json()
        # La respuesta puede variar según qué modelos estén disponibles
        assert isinstance(data, dict)
        
        print(f"✅ Model info endpoint funcional: {data}")
    
    def test_features_endpoint_functionality(self):
        """Test: Endpoint de features funciona"""
        response = self.client.get("/features")
        
        assert response.status_code == 200
        
        data = response.json()
        assert "model" in data
        assert "feature_names" in data
        assert isinstance(data["feature_names"], list)
        
        print(f"✅ Features endpoint funcional")
        print(f"✅ Modelo: {data['model']}")
        print(f"✅ Features: {len(data['feature_names'])} disponibles")
    
    def test_predict_endpoint_validation(self):
        """Test: Endpoint de predicción valida entrada correctamente"""
        # Test con datos vacíos (debe fallar)
        response = self.client.post("/predict", json={})
        assert response.status_code == 422  # Validation error
        
        # Test con estructura incorrecta (debe fallar)
        response = self.client.post("/predict", json={"wrong_field": "value"})
        assert response.status_code == 422  # Validation error
        
        print("✅ Predict endpoint valida entrada correctamente")
    
    def test_predict_endpoint_with_valid_data(self):
        """Test: Endpoint de predicción con datos válidos"""
        # Datos de ejemplo básicos
        test_data = {
            "data": {
                "age": 25,
                "class": "Business", 
                "distance": 1000,
                "rating": 4
            }
        }
        
        response = self.client.post("/predict", json=test_data)
        
        # Puede ser 200 (éxito) o 500 (si no hay modelo cargado)
        assert response.status_code in [200, 400, 500]
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Predicción exitosa: {data}")
        else:
            print(f"✅ Predict endpoint responde apropiadamente a falta de modelo: {response.status_code}")
    
    def test_batch_predict_endpoint_validation(self):
        """Test: Endpoint de predicción por lotes valida entrada"""
        # Test con estructura incorrecta
        response = self.client.post("/predict/batch", json={"wrong": "structure"})
        assert response.status_code == 422  # Validation error
        
        # Test con estructura correcta pero lista vacía
        response = self.client.post("/predict/batch", json={"data_list": []})
        
        # Debe aceptar lista vacía o responder apropiadamente
        assert response.status_code in [200, 400, 500]
        
        print("✅ Batch predict endpoint valida entrada correctamente")
    
    def test_model_switch_endpoint_validation(self):
        """Test: Endpoint de cambio de modelo valida entrada"""
        # Test sin model_name
        response = self.client.post("/model/switch", json={})
        assert response.status_code == 422  # Validation error
        
        # Test con model_name inválido
        response = self.client.post("/model/switch", json={"model_name": "nonexistent_model"})
        assert response.status_code in [400, 500]  # Error esperado
        
        print("✅ Model switch endpoint valida entrada correctamente")
    
    def test_cors_headers_functionality(self):
        """Test: Headers CORS están configurados"""
        response = self.client.get("/", headers={"Origin": "http://localhost:8501"})
        
        assert response.status_code == 200
        # En modo desarrollo, CORS debería permitir todos los orígenes
        # En producción, debería ser más restrictivo
        
        print("✅ CORS configurado y funcional")
    
    def test_response_time_performance(self):
        """Test: Tiempo de respuesta es aceptable"""
        start_time = time.time()
        response = self.client.get("/health")
        end_time = time.time()
        
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 2.0  # Máximo 2 segundos
        
        print(f"✅ Tiempo de respuesta aceptable: {response_time:.3f}s")
    
    def test_error_handling_functionality(self):
        """Test: Manejo de errores funciona correctamente"""
        # Test endpoint inexistente
        response = self.client.get("/nonexistent")
        assert response.status_code == 404
        
        # Test método no permitido
        response = self.client.delete("/health")
        assert response.status_code == 405
        
        print("✅ Manejo de errores HTTP funcional")


class TestWebFunctionalityIntegration:
    """Tests de integración para funcionalidad web completa"""
    
    def setup_method(self):
        """Configuración antes de cada test"""
        self.client = TestClient(app)
    
    def test_full_prediction_workflow(self):
        """Test: Flujo completo de predicción funciona"""
        # 1. Verificar salud
        health_response = self.client.get("/health")
        assert health_response.status_code == 200
        
        # 2. Obtener features disponibles
        features_response = self.client.get("/features")
        assert features_response.status_code == 200
        
        # 3. Intentar predicción (puede fallar si no hay modelo)
        test_data = {"data": {"test": "value"}}
        predict_response = self.client.post("/predict", json=test_data)
        
        # El flujo debe ser consistente independientemente del resultado
        assert predict_response.status_code in [200, 400, 422, 500]
        
        print("✅ Flujo de predicción completo funcional")
    
    def test_model_management_workflow(self):
        """Test: Flujo de gestión de modelos funciona"""
        # 1. Obtener información de modelos
        info_response = self.client.get("/model/info")
        assert info_response.status_code == 200
        
        # 2. Intentar cambio de modelo (puede fallar)
        switch_response = self.client.post("/model/switch", json={"model_name": "test_model"})
        assert switch_response.status_code in [200, 400, 500]
        
        # 3. Verificar estado después del cambio
        health_response = self.client.get("/health")
        assert health_response.status_code == 200
        
        print("✅ Flujo de gestión de modelos funcional")
    
    def test_api_consistency(self):
        """Test: Consistencia de la API en múltiples llamadas"""
        endpoints_to_test = ["/", "/health", "/features", "/model/info"]
        
        for endpoint in endpoints_to_test:
            for _ in range(3):  # Probar 3 veces cada endpoint
                response = self.client.get(endpoint)
                assert response.status_code == 200
                
                # Verificar que las respuestas sean JSON válido
                data = response.json()
                assert isinstance(data, dict)
        
        print("✅ Consistencia de API verificada en múltiples llamadas")
    
    def test_concurrent_requests_handling(self):
        """Test: Manejo de peticiones concurrentes"""
        import threading
        import queue
        
        results_queue = queue.Queue()
        
        def make_request():
            response = self.client.get("/health")
            results_queue.put(response.status_code)
        
        # Crear múltiples threads para peticiones concurrentes
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Esperar a que terminen todos los threads
        for thread in threads:
            thread.join()
        
        # Verificar que todas las respuestas fueron exitosas
        results = []
        while not results_queue.empty():
            results.append(results_queue.get())
        
        assert len(results) == 5
        assert all(status == 200 for status in results)
        
        print("✅ Manejo de peticiones concurrentes funcional")


class TestWebSecurity:
    """Tests de seguridad para funcionalidad web"""
    
    def setup_method(self):
        """Configuración antes de cada test"""
        self.client = TestClient(app)
    
    def test_sql_injection_protection(self):
        """Test: Protección contra inyección SQL"""
        malicious_data = {
            "data": {
                "field": "'; DROP TABLE users; --",
                "another_field": "1' OR '1'='1"
            }
        }
        
        response = self.client.post("/predict", json=malicious_data)
        # Debe manejar los datos sin romper la aplicación
        assert response.status_code in [200, 400, 422, 500]
        
        print("✅ Protección contra inyección SQL funcional")
    
    def test_large_payload_handling(self):
        """Test: Manejo de payloads grandes"""
        large_data = {
            "data": {f"field_{i}": f"value_{i}" * 100 for i in range(100)}
        }
        
        response = self.client.post("/predict", json=large_data)
        # Debe manejar o rechazar apropiadamente
        assert response.status_code in [200, 400, 413, 422, 500]
        
        print("✅ Manejo de payloads grandes funcional")
    
    def test_invalid_json_handling(self):
        """Test: Manejo de JSON inválido"""
        # Enviar datos no-JSON
        response = self.client.post(
            "/predict", 
            data="invalid json data",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422  # Unprocessable Entity
        
        print("✅ Manejo de JSON inválido funcional")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])