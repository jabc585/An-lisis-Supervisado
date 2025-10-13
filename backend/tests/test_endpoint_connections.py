"""
Test de mockeo de conexiones a endpoints
Simula llamadas a endpoints sin hacer peticiones reales

Ejecutar: pytest backend/tests/test_endpoint_connections.py -v
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
import json
from pathlib import Path
import sys

# Agregar el directorio del proyecto al path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Imports después de agregar al path
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.config import settings


class TestEndpointConnections:
    """Tests para mockear conexiones a endpoints sin peticiones reales"""
    
    def setup_method(self):
        """Configuración antes de cada test"""
        self.client = TestClient(app)
    
    def test_root_endpoint_mocked(self):
        """Test: Endpoint raíz con configuración mockeada"""
        with patch('backend.app.main.settings') as mock_settings:
            mock_settings.VERSION = "1.0.0-test"
            mock_settings.APP_NAME = "Test API"
            
            response = self.client.get("/")
            
            assert response.status_code == 200
            data = response.json()
            assert "message" in data
            assert "version" in data
            assert "endpoints" in data
            print(f"✅ Root endpoint respuesta: {data}")
    
    @patch('backend.app.main.satisfaction_model')
    def test_predict_endpoint_mocked(self, mock_model):
        """Test: Endpoint de predicción con modelo mockeado"""
        # Configurar mock del modelo
        mock_model.loaded_models = {"test_model": MagicMock()}
        mock_model.current_model = "test_model"
        mock_model.predict.return_value = {
            "prediction": "satisfied",
            "confidence": 0.85,
            "model_used": "test_model"
        }
        
        # Mock de validate_input_data
        with patch('backend.app.main.validate_input_data', return_value=True):
            test_data = {
                "data": {
                    "age": 25,
                    "class": "Business",
                    "distance": 1000,
                    "wifi_service": 4
                }
            }
            
            response = self.client.post("/predict", json=test_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "prediction" in data
            assert data["prediction"] == "satisfied"
            print(f"✅ Predict endpoint respuesta: {data}")
    
    @patch('backend.app.main.satisfaction_model')
    def test_batch_predict_endpoint_mocked(self, mock_model):
        """Test: Endpoint de predicción por lotes con modelo mockeado"""
        # Configurar mock del modelo
        mock_model.loaded_models = {"test_model": MagicMock()}
        mock_model.current_model = "test_model"
        mock_model.batch_predict.return_value = [
            {"prediction": "satisfied", "confidence": 0.85},
            {"prediction": "dissatisfied", "confidence": 0.92}
        ]
        
        with patch('backend.app.main.validate_input_data', return_value=True):
            test_data = {
                "data_list": [
                    {"age": 25, "class": "Business"},
                    {"age": 45, "class": "Economy"}
                ]
            }
            
            response = self.client.post("/predict/batch", json=test_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "predictions" in data
            assert len(data["predictions"]) == 2
            print(f"✅ Batch predict endpoint respuesta: {len(data['predictions'])} predicciones")
    
    @patch('backend.app.main.satisfaction_model')
    def test_features_endpoint_mocked(self, mock_model):
        """Test: Endpoint de features con modelo mockeado"""
        # Mock del modelo con features
        mock_active_model = MagicMock()
        mock_active_model.feature_names_in_ = ["age", "class", "distance", "wifi_service"]
        
        mock_model.loaded_models = {"test_model": mock_active_model}
        mock_model.current_model = "test_model"
        
        response = self.client.get("/features")
        
        assert response.status_code == 200
        data = response.json()
        assert "model" in data
        assert "feature_names" in data
        assert data["model"] == "test_model"
        assert len(data["feature_names"]) == 4
        print(f"✅ Features endpoint respuesta: {data}")
    
    @patch('backend.app.main.satisfaction_model')
    def test_model_info_endpoint_mocked(self, mock_model):
        """Test: Endpoint de información del modelo mockeado"""
        mock_model.get_model_info.return_value = {
            "current_model": "test_model",
            "available_models": ["model1", "model2", "model3"],
            "loaded_models": ["test_model"],
            "model_type": "sklearn.linear_model.LogisticRegression"
        }
        
        response = self.client.get("/model/info")
        
        assert response.status_code == 200
        data = response.json()
        assert "current_model" in data
        assert "available_models" in data
        assert data["current_model"] == "test_model"
        print(f"✅ Model info endpoint respuesta: {data}")
    
    @patch('backend.app.main.satisfaction_model')
    def test_model_switch_endpoint_mocked(self, mock_model):
        """Test: Endpoint de cambio de modelo mockeado"""
        # Mock para carga exitosa de modelo
        mock_model.load_model.return_value = True
        mock_model.get_model_info.return_value = {
            "current_model": "new_model",
            "status": "loaded"
        }
        
        test_data = {"model_name": "new_model"}
        response = self.client.post("/model/switch", json=test_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["current_model"] == "new_model"
        
        # Verificar que load_model fue llamado con el nombre correcto
        mock_model.load_model.assert_called_once_with("new_model")
        print(f"✅ Model switch endpoint respuesta: {data}")
    
    @patch('backend.app.main.satisfaction_model')
    def test_model_switch_failure_mocked(self, mock_model):
        """Test: Fallo en cambio de modelo mockeado"""
        # Mock para falla en carga de modelo
        mock_model.load_model.return_value = False
        
        test_data = {"model_name": "nonexistent_model"}
        response = self.client.post("/model/switch", json=test_data)
        
        # El endpoint puede devolver 400 o 500 dependiendo del tipo de error
        assert response.status_code in [400, 500]
        data = response.json()
        assert "detail" in data
        print(f"✅ Model switch failure respuesta: {data}")
    
    @patch('backend.app.main.satisfaction_model')
    def test_health_endpoint_mocked(self, mock_model):
        """Test: Endpoint de salud con estado mockeado"""
        mock_model.current_model = "healthy_model"
        
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "model_loaded" in data
        assert "current_model" in data
        assert "version" in data
        assert data["status"] == "ok"
        assert data["current_model"] == "healthy_model"
        print(f"✅ Health endpoint respuesta: {data}")


class TestDatabaseConnectionMocking:
    """Tests para mockear conexiones a la base de datos"""
    
    def setup_method(self):
        """Configuración antes de cada test"""
        self.client = TestClient(app)
    
    @patch('backend.app.main.sqlite3.connect')
    @patch('backend.app.main.verify_file_integrity')
    @patch('backend.app.main.validate_path')
    def test_database_connection_mocked(self, mock_validate_path, mock_verify_file, mock_sqlite_connect):
        """Test: Conexión a base de datos completamente mockeada"""
        # Configurar mocks
        mock_validate_path.return_value = Path("/mocked/db/path.db")
        mock_verify_file.return_value = True
        
        mock_connection = MagicMock()
        mock_sqlite_connect.return_value = mock_connection
        
        # Importar y usar la función de conexión
        from backend.app.main import get_db_connection
        
        conn = get_db_connection()
        
        # Verificaciones
        assert conn == mock_connection
        mock_validate_path.assert_called_once()
        mock_verify_file.assert_called_once()
        mock_sqlite_connect.assert_called_once()
        print("✅ Conexión a DB mockeada exitosamente")
    
    @patch('backend.app.main.validate_path')
    def test_database_connection_security_failure_mocked(self, mock_validate_path):
        """Test: Fallo de seguridad en conexión a DB mockeado"""
        # Mock que simula fallo de validación de path
        mock_validate_path.side_effect = ValueError("Path no permitido")
        
        from backend.app.main import get_db_connection
        
        with pytest.raises(Exception):  # HTTPException se convierte en Exception en TestClient
            get_db_connection()
        
        print("✅ Fallo de seguridad en DB detectado correctamente")


class TestExternalAPICallsMocking:
    """Tests para mockear llamadas a APIs externas (si las hubiera)"""
    
    @patch('requests.get')
    def test_external_api_call_mocked(self, mock_requests_get):
        """Test: Llamada a API externa mockeada"""
        # Este es un ejemplo de cómo mockear una llamada externa
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "external_data": "mocked_value",
            "status": "success"
        }
        mock_requests_get.return_value = mock_response
        
        # Aquí irían llamadas a funciones que usen requests
        # Como ejemplo, simplemente verificamos que el mock funciona
        import requests
        response = requests.get("https://api.example.com/data")
        
        assert response.status_code == 200
        data = response.json()
        assert data["external_data"] == "mocked_value"
        print(f"✅ API externa mockeada: {data}")
    
    @patch('requests.post')
    def test_external_api_post_mocked(self, mock_requests_post):
        """Test: POST a API externa mockeado"""
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": "12345", "created": True}
        mock_requests_post.return_value = mock_response
        
        import requests
        response = requests.post("https://api.example.com/create", json={"test": "data"})
        
        assert response.status_code == 201
        data = response.json()
        assert data["created"] is True
        print(f"✅ POST a API externa mockeado: {data}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])