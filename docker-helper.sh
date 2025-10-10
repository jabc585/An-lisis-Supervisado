#!/bin/bash

# ============================================
# Docker Helper Script
# Facilita el uso de Docker Compose
# ============================================

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Banner
echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════╗"
echo "║     Airline Passenger Satisfaction - Docker CLI      ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Función para mostrar ayuda
show_help() {
    echo -e "${GREEN}Uso:${NC} ./docker-helper.sh [comando]"
    echo ""
    echo -e "${YELLOW}Comandos disponibles:${NC}"
    echo ""
    echo "  ${BLUE}full${NC}        - Ejecuta el pipeline completo (ETL + API + UI)"
    echo "  ${BLUE}etl${NC}         - Solo ejecuta el ETL (procesamiento de datos)"
    echo "  ${BLUE}api${NC}         - Solo inicia el backend API"
    echo "  ${BLUE}ui${NC}          - Solo inicia el frontend UI"
    echo "  ${BLUE}eda${NC}         - Inicia Jupyter Lab para análisis"
    echo "  ${BLUE}train${NC}       - Ejecuta entrenamiento de modelos"
    echo ""
    echo "  ${BLUE}build${NC}       - Construye las imágenes Docker"
    echo "  ${BLUE}rebuild${NC}     - Re-construye sin caché"
    echo "  ${BLUE}logs${NC}        - Muestra logs de todos los servicios"
    echo "  ${BLUE}stop${NC}        - Detiene todos los servicios"
    echo "  ${BLUE}clean${NC}       - Limpia contenedores, volúmenes e imágenes"
    echo "  ${BLUE}status${NC}      - Muestra el estado de los servicios"
    echo "  ${BLUE}shell${NC}       - Abre una shell interactiva en el contenedor"
    echo ""
    echo "  ${BLUE}help${NC}        - Muestra esta ayuda"
    echo ""
    echo -e "${GREEN}Ejemplos:${NC}"
    echo "  ./docker-helper.sh full      # Ejecuta todo"
    echo "  ./docker-helper.sh etl       # Solo ETL"
    echo "  ./docker-helper.sh logs      # Ver logs"
    echo ""
}

# Función para verificar que Docker está instalado
check_docker() {
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}Error: Docker no está instalado${NC}"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        echo -e "${RED}Error: Docker Compose no está instalado${NC}"
        exit 1
    fi
}

# Función para construir imágenes
build_images() {
    echo -e "${YELLOW}Construyendo imágenes Docker...${NC}"
    docker-compose build
    echo -e "${GREEN}✓ Imágenes construidas exitosamente${NC}"
}

# Función para rebuild sin caché
rebuild_images() {
    echo -e "${YELLOW}Re-construyendo imágenes sin caché...${NC}"
    docker-compose build --no-cache
    echo -e "${GREEN}✓ Imágenes re-construidas exitosamente${NC}"
}

# Función para ejecutar pipeline completo
run_full() {
    echo -e "${YELLOW}Ejecutando pipeline completo...${NC}"
    docker-compose --profile full up --build
}

# Función para ejecutar ETL
run_etl() {
    echo -e "${YELLOW}Ejecutando ETL...${NC}"
    docker-compose --profile etl run --rm etl
    echo -e "${GREEN}✓ ETL completado${NC}"
}

# Función para ejecutar API
run_api() {
    echo -e "${YELLOW}Iniciando API...${NC}"
    docker-compose --profile api up api
}

# Función para ejecutar UI
run_ui() {
    echo -e "${YELLOW}Iniciando UI...${NC}"
    docker-compose --profile ui up ui
}

# Función para ejecutar EDA
run_eda() {
    echo -e "${YELLOW}Iniciando Jupyter Lab...${NC}"
    echo -e "${BLUE}Accede a: http://localhost:8888${NC}"
    docker-compose --profile eda up eda
}

# Función para ejecutar training
run_train() {
    echo -e "${YELLOW}Ejecutando entrenamiento de modelos...${NC}"
    docker-compose --profile train run --rm train
    echo -e "${GREEN}✓ Entrenamiento completado${NC}"
}

# Función para ver logs
show_logs() {
    echo -e "${YELLOW}Mostrando logs...${NC}"
    docker-compose logs -f
}

# Función para detener servicios
stop_services() {
    echo -e "${YELLOW}Deteniendo servicios...${NC}"
    docker-compose down
    echo -e "${GREEN}✓ Servicios detenidos${NC}"
}

# Función para limpiar
clean_all() {
    echo -e "${RED}¿Estás seguro de que quieres limpiar todos los contenedores, volúmenes e imágenes? (y/n)${NC}"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}Limpiando...${NC}"
        docker-compose down -v --rmi all
        echo -e "${GREEN}✓ Limpieza completada${NC}"
    else
        echo -e "${BLUE}Operación cancelada${NC}"
    fi
}

# Función para mostrar estado
show_status() {
    echo -e "${YELLOW}Estado de los servicios:${NC}"
    docker-compose ps
}

# Función para abrir shell
open_shell() {
    echo -e "${YELLOW}Abriendo shell interactiva...${NC}"
    docker-compose run --rm pipeline bash
}

# Verificar Docker
check_docker

# Procesar comando
case "${1:-help}" in
    full)
        run_full
        ;;
    etl)
        run_etl
        ;;
    api)
        run_api
        ;;
    ui)
        run_ui
        ;;
    eda)
        run_eda
        ;;
    train)
        run_train
        ;;
    build)
        build_images
        ;;
    rebuild)
        rebuild_images
        ;;
    logs)
        show_logs
        ;;
    stop)
        stop_services
        ;;
    clean)
        clean_all
        ;;
    status)
        show_status
        ;;
    shell)
        open_shell
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo -e "${RED}Comando desconocido: $1${NC}"
        echo ""
        show_help
        exit 1
        ;;
esac