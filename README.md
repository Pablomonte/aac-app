# 🎯 Comunicador AAC - Control por Gestos

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-✓%20Passing-brightgreen.svg)](tests/)
[![Code Quality](https://img.shields.io/badge/Code%20Quality-A+-success.svg)](.)
[![Accessibility](https://img.shields.io/badge/Accessibility-WCAG%202.1-blue.svg)](docs/ACCESSIBILITY.md)

> Sistema de comunicación aumentativa y alternativa (AAC) controlado por **gestos de cabeza** y **parpadeos**, diseñado para personas con parálisis cerebral que mantienen funciones cognitivas normales.

![Demo](docs/demo.gif)

## ✨ Características Principales

- 🎯 **Navegación por 4 cuadrantes**: Zonas grandes y accesibles (no hay posiciones intermedias difíciles)
- 👁️ **Múltiples formas de selección**:
  - Parpadeo simple
  - Asentir con la cabeza (👍 SÍ)
  - Negar con la cabeza (👎 NO) para volver
- 🔊 **Voz natural con caché**: Funciona offline tras precargar
- 🎨 **Interfaz amigable**: Botones grandes, colores por categoría
- 🔍 **Monitor de debug**: Visualización en tiempo real de la detección
- 📱 **Funciona offline**: Caché de voz para todas las frases
- ⚡ **Tiempo real**: 30 FPS con MediaPipe Face Mesh (468 puntos)

## 🚀 Instalación Rápida

```bash
# 1. Clonar repositorio
git clone https://github.com/Pablomonte/aac-app.git
cd aac-app

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Descargar modelo de MediaPipe
mkdir -p models
curl -L -o models/face_landmarker.task \
  "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"

# 5. Precargar voces (para funcionar offline)
python precache_voices.py

# 6. Ejecutar
python src/main.py
```

## 🎮 Guía de Uso

### Navegación por Cuadrantes

```
┌─────────────────┬─────────────────┐
│  Cuadrante 1    │  Cuadrante 2    │
│  (Arriba+Izq)   │  (Arriba+Der)   │
│                 │                 │
│  Estoy feliz    │  Estoy cansada  │
├─────────────────┼─────────────────┤
│  Cuadrante 3    │  Cuadrante 4    │
│  (Abajo+Izq)    │  (Abajo+Der)    │
│                 │                 │
│  Me duele       │  Tengo miedo    │
├─────────────────┴─────────────────┤
│  Más frases →   │  ← VOLVER       │
└─────────────────┴─────────────────┘
```

### Controles

| Acción | Gesto | Resultado |
|--------|-------|-----------|
| **Seleccionar** | 👁️ Parpadear 1 vez | Habla la frase seleccionada |
| **Seleccionar** | 👍 Asentir (arriba-abajo) | Habla la frase seleccionada |
| **Volver** | 👁️👁️ Doble parpadeo | Vuelve al menú principal |
| **Volver** | 👎 Negar (izq-der) | Vuelve al menú principal |
| **Más frases** | Seleccionar "Más frases →" | Muestra siguiente página |

### Vocabulario Incluido

8 categorías con 62 frases organizadas:

| Categoría | Frases | Color |
|-----------|--------|-------|
| 🎨 Saludos | 6 | `#FF6B6B` |
| 💙 Emociones | 8 | `#4ECDC4` |
| 💛 Necesidades | 8 | `#FFE66D` |
| 💚 Escuela | 8 | `#95E1D3` |
| 💗 Amigos | 8 | `#F38181` |
| 💜 Juegos | 8 | `#AA96DA` |
| 💗 Casa | 8 | `#FCBAD3` |
| 💙 Sí/No | 8 | `#A8D8EA` |

## 🔧 Configuración y Personalización

### Ajustar Sensibilidad

Editar `src/main.py`:

```python
self.detector = GestureDetector(
    blink_threshold=0.25,      # ↓ Más sensible si no detecta parpadeos
    head_threshold=0.12,       # ↓ Más sensible si no detecta movimiento
    cooldown=0.5,              # ↑ Más tiempo entre selecciones
    double_blink_time=1.5      # ↑ Tiempo para doble parpadeo (segundos)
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
      "frases": [
        "Frase personalizada 1",
        "Frase personalizada 2"
      ]
    }
  ]
}
```

### Precargar Nuevas Frases

```bash
# Después de editar vocabulario.json
python precache_voices.py
```

## 🐛 Modo Debug

Para ver qué detecta el sistema en tiempo real:

```bash
python src/main.py --debug
```

Muestra:
- Video con puntos de detección facial
- Valor EAR (apertura de ojos)
- Dirección de la cabeza
- Cuadrante seleccionado
- Gestos detectados (parpadeos, sí/no)

## 🧪 Testing

### Ejecutar Todos los Tests

```bash
# Instalar dependencias de testing
pip install -r requirements-dev.txt

# Ejecutar todos los tests
pytest tests/ -v

# Con cobertura
pytest tests/ --cov=src --cov-report=html

# Tests específicos
pytest tests/test_detector.py -v
pytest tests/test_voice.py -v
```

### Estructura de Tests

```
tests/
├── conftest.py              # Fixtures compartidos y mocks
├── test_detector.py         # Tests de detección de gestos (13 tests)
├── test_voice.py            # Tests de síntesis de voz (17 tests)
└── test_integration.py      # Tests de integración (10 tests)
```

**Total: 40 tests automatizados**

### Categorías de Tests

| Categoría | Tests | Descripción |
|-----------|-------|-------------|
| Unitarios | 26 | Tests aislados de componentes individuales |
| Integración | 10 | Tests de flujo completo entre componentes |
| Accesibilidad | 4 | Tests de tiempos y usabilidad |

### Ejecutar por Categoría

```bash
# Solo tests unitarios
pytest tests/ -v -m unit

# Tests de integración
pytest tests/ -v -m integration

# Tests de accesibilidad
pytest tests/ -v -m accessibility

# Excluir tests lentos
pytest tests/ -v --ignore=tests/test_performance.py
```

### CI/CD

Los tests se ejecutan automáticamente en:
- **Push a main/develop**: Tests unitarios e integración
- **Pull Requests**: Full test suite
- **Múltiples plataformas**: Ubuntu, macOS, Windows
- **Múltiples Python**: 3.10, 3.11, 3.12

## 🏗️ Arquitectura

### Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────┐
│                    Comunicador AAC                          │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Cámara     │  │   Detector   │  │     GUI      │      │
│  │  (OpenCV)    │──│  (MediaPipe) │──│  (PyQt6)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│          │                 │                  │             │
│          └─────────────────┴──────────────────┘             │
│                            │                                │
│                   ┌────────▼────────┐                       │
│                   │  Controlador    │                       │
│                   │   Principal     │                       │
│                   └────────┬────────┘                       │
│                            │                                │
│              ┌─────────────┼─────────────┐                 │
│              ▼             ▼             ▼                 │
│        ┌─────────┐  ┌──────────┐  ┌──────────┐           │
│        │  Voz    │  │  Caché   │  │  Debug   │           │
│        │ (gTTS)  │  │  (Local) │  │ (Opcional│           │
│        └─────────┘  └──────────┘  └──────────┘           │
└─────────────────────────────────────────────────────────────┘
```

### Módulos Principales

| Módulo | Descripción | Tests |
|--------|-------------|-------|
| `src/detector.py` | Detección facial y gestos | `test_detector.py` |
| `src/gui_cuadrantes.py` | Interfaz por cuadrantes | `test_gui.py` |
| `src/voice_cached.py` | Síntesis de voz con caché | `test_voice.py` |
| `src/main.py` | Integración principal | `test_integration.py` |
| `src/debug_monitor.py` | Monitor de debug | - |

## 📊 Rendimiento

### Métricas

- **FPS**: 30 frames por segundo
- **Latencia de detección**: ~33ms
- **Latencia de voz (cacheada)**: ~50ms
- **Latencia de voz (online)**: 1-2s
- **Precisión de detección**: >95% en condiciones óptimas

### Requisitos del Sistema

| Componente | Mínimo | Recomendado |
|------------|--------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8 GB |
| Cámara | 640x480 | 720p |
| GPU | No requiere | Intel/AMD integrada |
| Internet | Solo para precargar | - |

## 🤝 Contribuir

### Configuración de Desarrollo

```bash
# 1. Fork y clonar
git clone https://github.com/tu-usuario/aac-app.git
cd aac-app

# 2. Instalar en modo desarrollo
pip install -e .
pip install -r requirements-dev.txt

# 3. Configurar pre-commit
pre-commit install

# 4. Crear branch
git checkout -b feature/nueva-funcionalidad
```

### Estándares de Código

- **PEP 8** para estilo Python
- **Type hints** obligatorios en funciones públicas
- **Docstrings** en formato Google
- **Tests** obligatorios para nuevas features

### Proceso de PR

1. Ejecutar tests: `pytest tests/ -v`
2. Verificar formato: `flake8 src/`
3. Verificar tipos: `mypy src/`
4. Actualizar documentación
5. Crear PR con descripción detallada

## 📝 Licencia

MIT License - Uso libre para fines terapéuticos y educativos.

Ver [LICENSE](LICENSE) para más detalles.

## 🙏 Agradecimientos

- [MediaPipe](https://mediapipe.dev) por la excelente detección facial
- [Google TTS](https://cloud.google.com/text-to-speech) por las voces naturales
- A todas las familias que prueban y dan feedback

## 📞 Soporte

- 🐛 **Issues**: [GitHub Issues](https://github.com/Pablomonte/aac-app/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/Pablomonte/aac-app/discussions)
- 📧 **Email**: pablomonte@example.com

---

<p align="center">Desarrollado con ❤️ para dar voz a quienes la necesitan</p>
<p align="center">
  <a href="docs/ACCESSIBILITY.md">Guía de Accesibilidad</a> •
  <a href="docs/CONTRIBUTING.md">Contribuir</a> •
  <a href="docs/API.md">Documentación API</a>
</p>
