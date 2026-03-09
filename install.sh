#!/bin/bash
# Script de instalación para Comunicador AAC

echo "=== Instalación del Comunicador AAC ==="
echo

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 no está instalado"
    exit 1
fi

echo "✓ Python 3 encontrado"

# Verificar pip
if ! command -v pip3 &> /dev/null; then
    echo "Instalando pip..."
    sudo apt-get update
    sudo apt-get install -y python3-pip
fi

echo "✓ pip encontrado"

# Instalar dependencias del sistema (Ubuntu/Debian)
echo "Instalando dependencias del sistema..."
sudo apt-get update
sudo apt-get install -y \
    python3-venv \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libqt6widgets6 \
    libqt6gui6 \
    libqt6core6 \
    libpulse0 \
    espeak \
    libespeak1 \
    v4l-utils

echo "✓ Dependencias del sistema instaladas"

# Crear entorno virtual
echo "Creando entorno virtual..."
python3 -m venv venv
source venv/bin/activate

echo "✓ Entorno virtual creado"

# Instalar dependencias Python
echo "Instalando dependencias Python..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✓ Dependencias Python instaladas"

echo
echo "=== Instalación completada ==="
echo
echo "Para ejecutar:"
echo "  source venv/bin/activate"
echo "  python src/main.py"
echo
echo "Nota: Asegurate de tener la cámara web conectada"
echo
