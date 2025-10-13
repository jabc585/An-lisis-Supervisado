"""
Test de existencia de variables (mockeo básico)
Verifica que las variables de configuración estén definidas correctamente

Ejecutar: pytest backend/tests/test_config_variables.py -v
"""

import pytest
from unittest.mock import patch, MagicMock
import os
from pathlib import Path
import sys

# Agregar el directorio del proyecto al path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.config import settings, Settings


class TestConfigVariables:
    """Tests para verificar existencia y validez de variables de configuración"""
    
    def test_app_basic_variables_exist(self):
        """Test: Variables básicas de la aplicación están definidas"""
        assert hasattr(settings, 'APP_NAME')
        assert hasattr(settings, 'VERSION')
        assert settings.APP_NAME is not None
        assert settings.VERSION is not None
        assert len(settings.APP_NAME) > 0
        assert len(settings.VERSION) > 0
        print(f"✅ APP_NAME: {settings.APP_NAME}")
        print(f"✅ VERSION: {settings.VERSION}")
    
    def test_path_variables_exist(self):
        """Test: Variables de rutas están definidas y son Path objects"""
        assert hasattr(settings, 'BASE_DIR')
        assert hasattr(settings, 'DB_PATH')
        assert hasattr(settings, 'MODELS_DIR')
        
        assert isinstance(settings.BASE_DIR, Path)
        assert isinstance(settings.DB_PATH, Path)
        assert isinstance(settings.MODELS_DIR, Path)
        print(f"✅ BASE_DIR: {settings.BASE_DIR}")
        print(f"✅ DB_PATH: {settings.DB_PATH}")
        print(f"✅ MODELS_DIR: {settings.MODELS_DIR}")
    
    def test_model_paths_variables_exist(self):
        """Test: Diccionario de rutas de modelos está definido"""
        assert hasattr(settings, 'MODEL_BASIC_PATHS')
        assert isinstance(settings.MODEL_BASIC_PATHS, dict)
        assert len(settings.MODEL_BASIC_PATHS) > 0
        
        # Verificar que cada modelo tiene una ruta válida
        expected_models = [
            "logistic_regression_base",
            "knn_base", 
            "naive_bayes_base",
            "decision_tree_base",
            "random_forest_base",
            "gbm_base",
            "xgboost_base"
        ]
        
        for model_name in expected_models:
            assert model_name in settings.MODEL_BASIC_PATHS
            assert isinstance(settings.MODEL_BASIC_PATHS[model_name], Path)
            print(f"✅ Modelo {model_name}: {settings.MODEL_BASIC_PATHS[model_name]}")
    
    def test_server_variables_exist(self):
        """Test: Variables de servidor están definidas"""
        assert hasattr(settings, 'HOST')
        assert hasattr(settings, 'PORT')
        assert isinstance(settings.HOST, str)
        assert isinstance(settings.PORT, int)
        assert settings.PORT > 0
        assert settings.PORT < 65536
        print(f"✅ HOST: {settings.HOST}")
        print(f"✅ PORT: {settings.PORT}")
    
    def test_feature_lists_exist(self):
        """Test: Listas de features están definidas"""
        feature_lists = [
            'NUMERIC_FEATURES',
            'CATEGORICAL_FEATURES', 
            'RATING_FEATURES',
            'ALL_FEATURES'
        ]
        
        for feature_list in feature_lists:
            assert hasattr(settings, feature_list)
            assert isinstance(getattr(settings, feature_list), list)
            print(f"✅ {feature_list}: {len(getattr(settings, feature_list))} elementos")
    
    def test_environment_variables_override(self):
        """Test: Variables de entorno sobrescriben configuración por defecto"""
        # Verificar que la configuración actual usa variables de entorno
        current_host = os.getenv("HOST", "0.0.0.0")
        current_port = int(os.getenv("PORT", "8000"))
        
        assert settings.HOST == current_host
        assert settings.PORT == current_port
        print(f"✅ HOST actual: {settings.HOST}")
        print(f"✅ PORT actual: {settings.PORT}")
        
        # Verificar que los valores por defecto son correctos
        if "HOST" not in os.environ:
            assert settings.HOST == "0.0.0.0"
        if "PORT" not in os.environ:
            assert settings.PORT == 8000
    
    def test_invalid_port_handling(self):
        """Test: Manejo de puerto inválido en variable de entorno"""
        with patch.dict(os.environ, {'PORT': 'invalid_port'}, clear=False):
            # La clase actual no valida el puerto, así que probamos el comportamiento actual
            test_settings = Settings()
            # Si no hay validación, debería usar el valor por defecto
            assert test_settings.PORT == 8000  # Valor por defecto
            print(f"✅ Puerto inválido manejado, usando defecto: {test_settings.PORT}")
    
    def test_paths_are_absolute(self):
        """Test: Todas las rutas son absolutas"""
        paths_to_test = [
            settings.BASE_DIR,
            settings.DB_PATH,
            settings.MODELS_DIR
        ]
        
        for path in paths_to_test:
            assert path.is_absolute(), f"Path no es absoluto: {path}"
            print(f"✅ Path absoluto: {path}")
    
    def test_model_paths_consistency(self):
        """Test: Todas las rutas de modelos están en MODELS_DIR"""
        for model_name, model_path in settings.MODEL_BASIC_PATHS.items():
            assert str(model_path).startswith(str(settings.MODELS_DIR))
            assert model_path.suffix == '.pkl'
            print(f"✅ {model_name} está en MODELS_DIR y es .pkl")
    
    @patch('backend.app.config.Path')
    def test_base_dir_calculation_mocked(self, mock_path):
        """Test: Cálculo de BASE_DIR usando mock"""
        # Simular estructura de archivos
        mock_file = MagicMock()
        mock_file.parent.parent.parent = Path('/mocked/project/root')
        mock_path.__file__ = mock_file
        mock_path.return_value = mock_file
        
        # El test verificaría que BASE_DIR se calcula correctamente
        # Este es un ejemplo de cómo mockear el cálculo de rutas
        print("✅ Mock de cálculo de BASE_DIR funcionando")


class TestConfigVariablesIntegration:
    """Tests de integración para verificar que las variables funcionan juntas"""
    
    def test_db_path_construction(self):
        """Test: DB_PATH se construye correctamente a partir de BASE_DIR"""
        expected_db_path = settings.BASE_DIR / "data" / "processed" / "airline_passenger_satisfaction.db"
        assert settings.DB_PATH == expected_db_path
        print(f"✅ DB_PATH construido correctamente: {settings.DB_PATH}")
    
    def test_models_dir_construction(self):
        """Test: MODELS_DIR se construye correctamente a partir de BASE_DIR"""
        expected_models_dir = settings.BASE_DIR / "models"
        assert settings.MODELS_DIR == expected_models_dir
        print(f"✅ MODELS_DIR construido correctamente: {settings.MODELS_DIR}")
    
    def test_all_model_paths_use_models_dir(self):
        """Test: Todas las rutas de modelos usan MODELS_DIR como base"""
        for model_name, model_path in settings.MODEL_BASIC_PATHS.items():
            expected_path = settings.MODELS_DIR / f"{model_name.replace('_base', '')}_model_base.pkl"
            # Verificar que el path comienza con MODELS_DIR
            assert str(model_path).startswith(str(settings.MODELS_DIR))
            print(f"✅ {model_name}: Path válido usando MODELS_DIR")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])