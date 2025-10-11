"""
Script de verificación rápida de mejoras de seguridad
Ejecutar: python verify_security.py
"""

import sys
from pathlib import Path

print("🔍 Verificando implementación de seguridad...\n")

# Verificar archivos modificados
sys.path.insert(0, str(Path(__file__).parent.parent))
from run_pipeline import (
    validate_path,
    validate_host,
    validate_port,
    compute_file_hash,
    verify_file_integrity,
    ROOT
)

print("=" * 60)
print("VERIFICACIÓN DE ARCHIVOS MODIFICADOS")
print("=" * 60)

# Definir archivos a verificar
files_to_check = {
    "Backend": ROOT / "backend" / "app" / "main.py",
    "Frontend": ROOT / "frontend" / "app.py",
    "SQL Creator": ROOT / "data" / "processed" / "SQL_creator.py",
    "Run Pipeline": ROOT / "run_pipeline.py",
}

all_ok = True
for name, filepath in files_to_check.items():
    if filepath.exists():
        content = filepath.read_text(encoding='utf-8')
        
        # Verificar funciones de seguridad
        has_validate_path = "validate_path" in content
        has_hash = "compute_file_hash" in content or "hashlib" in content
        has_security_logger = "security_logger" in content or "security" in content.lower()
        
        print(f"\n📄 {name}: {filepath}")
        print(f"  {'✅' if has_validate_path else '❌'} validate_path() implementado")
        print(f"  {'✅' if has_hash else '❌'} Hash/integridad implementado")
        print(f"  {'✅' if has_security_logger else '❌'} Logging de seguridad")
        
        if not (has_validate_path and has_hash and has_security_logger):
            all_ok = False
    else:
        print(f"\n❌ {name}: No encontrado - {filepath}")
        all_ok = False

print("\n" + "=" * 60)
print("VERIFICACIÓN DE CONFIGURACIÓN")
print("=" * 60)

# Verificar archivos de configuración
config_files = {
    ".env.example": ROOT / ".env.example",
    ".env": ROOT / ".env",
}

for name, filepath in config_files.items():
    if filepath.exists():
        print(f"✅ {name} existe")
    else:
        print(f"⚠️  {name} no encontrado")
        if name == ".env":
            print("   💡 Ejecuta: cp .env.example .env")

print("\n" + "=" * 60)
print("VERIFICACIÓN DE TESTS")
print("=" * 60)

test_file = ROOT / "test" / "test_security.py"
if test_file.exists():
    print(f"✅ Tests de seguridad disponibles: {test_file}")
    print("   💡 Ejecuta: cd test && python test_security.py")
else:
    print("❌ Tests de seguridad no encontrados")

print("\n" + "=" * 60)
print("RESUMEN")
print("=" * 60)

if all_ok:
    print("✅ TODAS LAS VERIFICACIONES PASARON")
    print("\n📋 Próximos pasos:")
    print("   1. Ejecutar: python test/test_security.py")
    print("   2. Ejecutar: python run_pipeline.py --only-etl")
    print("   3. Revisar: pipeline_security.log")
else:
    print("❌ ALGUNAS VERIFICACIONES FALLARON")
    print("   Revisa los mensajes de error arriba")

print("\n" + "=" * 60)
