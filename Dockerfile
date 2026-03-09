# Dockerfile para Comunicador AAC
# Compatibilidad: Linux con soporte GUI (requiere X11 forwarding o similar)

FROM python:3.11-slim

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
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
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Directorio de trabajo
WORKDIR /app

# Copiar dependencias e instalar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY src/ ./src/
COPY assets/ ./assets/

# Variables de entorno para Qt
ENV QT_QPA_PLATFORM=xcb
ENV DISPLAY=:0

# Puerto para streaming de debug (opcional)
EXPOSE 8080

# Comando por defecto
CMD ["python", "src/main.py"]
