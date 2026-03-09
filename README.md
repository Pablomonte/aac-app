# 🤖 Comunicador AAC - Control por Gestos

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)](https://mediapipe.dev)

> Sistema de comunicación aumentativa y alternativa controlado por **gestos de cabeza** y **parpadeos**, diseñado para personas con parálisis cerebral que mantienen funciones cognitivas normales.

![Demo](docs/demo.gif)

## ✨ Características

- 🎯 **Control por gestos**: Navegación con movimientos de cabeza (arriba/abajo/izquierda/derecha)
- 👁️ **Selección por parpadeo**: Parpadeo simple para seleccionar, doble para volver
- 🔊 **Voz natural**: Síntesis de voz con Google TTS (suena como un asistente virtual)
- 🎨 **Interfaz amigable**: Diseñada para niños, con botones grandes y colores
- 🔍 **Monitor de debug**: Visualización en tiempo real de qué detecta el sistema
- 📱 **Funciona offline**: Fallback a voz local si no hay internet
- ⚡ **Tiempo real**: Procesamiento a 30 FPS con MediaPipe

## 🎬 Demo

```bash
# Ejecutar comunicador
python src/main.py

# Modo debug (con monitor de detección)
python src/main.py --debug
```

## 🚀 Instalación Rápida

```bash
# Clonar repositorio
git clone https://github.com/Pablomonte/aac-app.git
cd aac-app

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Descargar modelo de MediaPipe
mkdir -p models
curl -L -o models/face_landmarker.task \
  "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"

# Ejecutar
python src/main.py
```

## 🎮 Uso

### Controles

| Gesto | Acción |
|-------|--------|
| 👤 **Cabeza izquierda** | Mover selección a la izquierda |
| 👤 **Cabeza derecha** | Mover selección a la derecha |
| 👤 **Cabeza arriba** | Subir una fila |
| 👤 **Cabeza abajo** | Bajar una fila |
| 👁️ **Parpadear 1 vez** | Seleccionar opción / Hablar frase |
| 👁️👁️ **Parpadear 2 veces** | Volver al menú anterior |

### Vocabulario Incluido

8 categorías con 62 frases:

- 🎨 **Saludos**: "¡Hola!", "Buenos días", "Gracias"...
- 💙 **Emociones**: "Estoy feliz", "Me duele algo"...
- 💛 **Necesidades**: "Tengo sed", "Necesito ayuda"...
- 💚 **Escuela**: "No entiendo", "¿Me puedes ayudar?"...
- 💗 **Amigos**: "¿Jugamos?", "Te extrañé"...
- 💜 **Juegos**: "Mi turno", "Otra vez"...
- 💗 **Casa**: "Quiero ver TV", "Llámame a mamá"...
- 💙 **Sí/No**: "Sí", "No", "Tal vez"...

## 🔧 Personalización

### Ajustar Sensibilidad

Editar `src/main.py`:

```python
self.detector = GestureDetector(
    blink_threshold=0.25,  # ↓ 0.20 si no detecta parpadeos
    head_threshold=0.15,   # ↓ 0.10 si no detecta cabeza
    cooldown=0.4           # ↑ 0.6 si es muy errático
)
```

### Editar Vocabulario

Modificar `assets/vocabulario.json`:

```json
{
  "categorias": [
    {
      "nombre": "Mis Frases",
      "color": "#FF6B6B",
      "frases": ["Mi frase personalizada", "Otra frase"]
    }
  ]
}
```

## 🔍 Modo Debug

El modo debug muestra en tiempo real:
- Video con puntos de detección facial
- Valor EAR (apertura de ojos)
- Dirección de la cabeza
- Gestos detectados

```bash
python src/main.py --debug
```

![Monitor de Debug](docs/debug_monitor.png)

## 🛠️ Tecnologías

- **OpenCV** - Captura de video
- **MediaPipe 0.10** - Detección facial (468 landmarks)
- **PyQt6** - Interfaz gráfica
- **gTTS** - Síntesis de voz natural (Google)
- **NumPy** - Procesamiento numérico

## 🏗️ Arquitectura

```
aac-app/
├── src/
│   ├── main.py              # Aplicación principal
│   ├── detector.py          # Detección de gestos (MediaPipe)
│   ├── gui.py               # Interfaz gráfica
│   ├── voice.py             # Síntesis de voz (gTTS + fallback)
│   └── debug_monitor.py     # Monitor de debug
├── assets/
│   └── vocabulario.json     # Frases organizadas
├── models/
│   └── face_landmarker.task # Modelo de MediaPipe
└── requirements.txt         # Dependencias
```

## 🤝 Contribuir

1. Fork el repositorio
2. Crea una branch (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agregar función X'`)
4. Push a la branch (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

MIT License - Uso libre para fines terapéuticos y educativos.

## 🙏 Agradecimientos

- MediaPipe por la excelente detección facial
- Google TTS por la voz natural
- A todas las familias que necesitan este tipo de herramientas

---

<p align="center">Desarrollado con ❤️ para dar voz a quienes la necesitan</p>
