#!/bin/bash
# Script de instalación optimizado para Comunicador AAC
# Ejecutar: ./install_deps.sh

set -e  # Detenerse en error

echo "============================================"
echo "Instalación de Dependencias AAC"
echo "============================================"
echo ""

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

cd "$(dirname "$0")"

# Verificar entorno virtual
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creando entorno virtual...${NC}"
    python3 -m venv venv
fi

# Activar entorno virtual
source venv/bin/activate

# Actualizar pip
echo -e "${YELLOW}Actualizando pip...${NC}"
pip install --upgrade pip

# Instalar dependencias una por una con progreso
echo ""
echo -e "${YELLOW}Instalando dependencias (esto puede tardar varios minutos)...${NC}"
echo ""

echo -e "${YELLOW}1/5 - numpy...${NC}"
pip install numpy --quiet

echo -e "${YELLOW}2/5 - opencv-python...${NC}"
pip install opencv-python --quiet

echo -e "${YELLOW}3/5 - mediapipe...${NC}"
pip install mediapipe --quiet

echo -e "${YELLOW}4/5 - PyQt6...${NC}"
pip install PyQt6 --quiet

echo -e "${YELLOW}5/5 - pyttsx3...${NC}"
pip install pyttsx3 --quiet

echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}✅ Instalación completada!${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo "Para probar la cámara:"
echo "  source venv/bin/activate"
echo "  python test_camera.py"
echo ""
echo "Para ejecutar el comunicador:"
echo "  source venv/bin/activate"
echo "  python src/main.py"
echo ""
