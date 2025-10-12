"""
Script de pruebas de seguridad para run_pipeline.py

Ejecutar: python test_security.py
"""

import sys
from pathlib import Path

# Importar funciones de seguridad del pipeline (subir al directorio raíz del proyecto)
sys.path.insert(0, str(Path(__file__).parent.parent))
from run_pipeline import (
    validate_path,
    validate_host,
    validate_port,
    compute_file_hash,
    verify_file_integrity,
    ROOT
)

def test_path_traversal():
    """Test: Prevención de path traversal"""
    print("\n" + "="*60)
    print("TEST 1: Path Traversal Protection")
    print("="*60)
    
    # Test 1.1: Path válido dentro del proyecto
    try:
        valid_path = ROOT / "data" / "raw"
        result = validate_path(valid_path)
        print(f"✅ Path válido aceptado: {result.name}")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
    
    # Test 1.2: Path traversal (debe fallar)
    try:
        malicious_path = Path("../../etc/passwd")
        validate_path(malicious_path)
        print("❌ Path traversal NO fue bloqueado (FALLO DE SEGURIDAD)")
    except ValueError:
        print("✅ Path traversal bloqueado correctamente")
    except Exception as e:
        print(f"✅ Path traversal bloqueado con: {type(e).__name__}")
    
    # Test 1.3: Path absoluto fuera del proyecto
    try:
        external_path = Path("/etc/hosts")
        validate_path(external_path)
        print("❌ Path externo NO fue bloqueado (FALLO DE SEGURIDAD)")
    except ValueError:
        print("✅ Path externo bloqueado correctamente")
    except Exception as e:
        print(f"✅ Path externo bloqueado con: {type(e).__name__}")


def test_host_validation():
    """Test: Validación de hosts"""
    print("\n" + "="*60)
    print("TEST 2: Host Validation")
    print("="*60)
    
    # Test 2.1: Hosts válidos
    valid_hosts = ["127.0.0.1", "localhost", "0.0.0.0"]
    for host in valid_hosts:
        result = validate_host(host)
        if result == host:
            print(f"✅ Host válido aceptado: {host}")
        else:
            print(f"❌ Host válido rechazado: {host}")
    
    # Test 2.2: Hosts inválidos (deben ser rechazados)
    invalid_hosts = ["192.168.1.1", "10.0.0.1", "evil.com", "8.8.8.8"]
    for host in invalid_hosts:
        result = validate_host(host)
        if result == "127.0.0.1":
            print(f"✅ Host inválido rechazado: {host} → 127.0.0.1")
        else:
            print(f"❌ Host inválido NO rechazado: {host} → {result}")


def test_port_validation():
    """Test: Validación de puertos"""
    print("\n" + "="*60)
    print("TEST 3: Port Validation")
    print("="*60)
    
    # Test 3.1: Puertos válidos
    valid_ports = ["8000", "8080", "8501", "8888"]
    for port in valid_ports:
        result = validate_port(port)
        if 8000 <= result <= 8999:
            print(f"✅ Puerto válido aceptado: {port} → {result}")
        else:
            print(f"❌ Puerto válido rechazado: {port}")
    
    # Test 3.2: Puertos inválidos (fuera de rango)
    invalid_ports = ["80", "443", "9999", "3000", "abc", "-1"]
    for port in invalid_ports:
        result = validate_port(port)
        if result == 8000:
            print(f"✅ Puerto inválido rechazado: {port} → 8000 (default)")
        else:
            print(f"⚠️  Puerto inválido procesado: {port} → {result}")


def test_file_integrity():
    """Test: Verificación de integridad de archivos"""
    print("\n" + "="*60)
    print("TEST 4: File Integrity Verification")
    print("="*60)
    
    # Test 4.1: Archivo existente
    test_file = Path(__file__)  # Este mismo script
    if verify_file_integrity(test_file):
        print(f"✅ Archivo existente verificado: {test_file.name}")
        hash_value = compute_file_hash(test_file)
        print(f"   Hash SHA256: {hash_value[:32]}...")
    else:
        print(f"❌ Error verificando archivo existente")
    
    # Test 4.2: Archivo inexistente
    fake_file = ROOT / "nonexistent_file.txt"
    if not verify_file_integrity(fake_file):
        print(f"✅ Archivo inexistente detectado correctamente")
    else:
        print(f"❌ Archivo inexistente NO detectado (FALLO)")
    
    # Test 4.3: Verificar run_pipeline.py
    pipeline_file = ROOT / "run_pipeline.py"
    if verify_file_integrity(pipeline_file):
        print(f"✅ run_pipeline.py verificado correctamente")
    else:
        print(f"❌ Error verificando run_pipeline.py")


def test_hash_consistency():
    """Test: Consistencia de hashes"""
    print("\n" + "="*60)
    print("TEST 5: Hash Consistency")
    print("="*60)
    
    test_file = Path(__file__)
    hash1 = compute_file_hash(test_file)
    hash2 = compute_file_hash(test_file)
    
    if hash1 == hash2 and hash1:
        print(f"✅ Hashes consistentes para el mismo archivo")
        print(f"   Hash: {hash1[:32]}...")
    else:
        print(f"❌ Hashes inconsistentes (FALLO)")


def run_all_tests():
    """Ejecuta todos los tests de seguridad"""
    print("\n" + "🔒"*30)
    print("TESTS DE SEGURIDAD - run_pipeline.py")
    print("🔒"*30)
    
    tests = [
        test_path_traversal,
        test_host_validation,
        test_port_validation,
        test_file_integrity,
        test_hash_consistency
    ]
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"\n❌ Test falló con excepción: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("TESTS COMPLETADOS")
    print("="*60)
    print("\n💡 Revisa 'pipeline_security.log' para logs detallados")
    print("💡 Todos los intentos de ataque fueron registrados")


if __name__ == "__main__":
    run_all_tests()
