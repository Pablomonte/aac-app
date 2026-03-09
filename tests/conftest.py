"""
Fixtures y configuración compartida para todos los tests.
"""
import pytest
import sys
import json
import time
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open
from collections import deque

# Asegurar que src está en el path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# ═══════════════════════════════════════════════════════════════════
# MOCKS DE MEDIAPIPE - Aplicar antes de cualquier import
# ═══════════════════════════════════════════════════════════════════

# Crear mocks para mediapipe antes de importar cualquier cosa
def _setup_mediapipe_mocks():
    """Configura los mocks de mediapipe."""
    mock_detector = MagicMock()
    mock_result = MagicMock()
    mock_result.face_landmarks = []
    mock_detector.detect.return_value = mock_result
    
    mock_face_landmarker_cls = MagicMock()
    mock_face_landmarker_cls.create_from_options.return_value = mock_detector
    
    mock_running_mode = MagicMock()
    mock_running_mode.IMAGE = 'IMAGE'
    
    # Mocks para BaseOptions
    mock_base_options = MagicMock()
    mock_base_options_cls = MagicMock()
    mock_base_options_cls.create_from_options.return_value = mock_base_options
    
    # Vision module con FaceLandmarker
    mock_vision = MagicMock()
    mock_vision.FaceLandmarker = mock_face_landmarker_cls
    mock_vision.BaseOptions = mock_base_options_cls
    mock_vision.FaceLandmarkerOptions = MagicMock()
    mock_vision.RunningMode = mock_running_mode
    
    # Tasks module
    mock_tasks = MagicMock()
    mock_tasks.vision = mock_vision
    
    # Python module dentro de tasks
    mock_python = MagicMock()
    mock_python.vision = mock_vision
    
    # MediaPipe principal
    mock_mp = MagicMock()
    mock_mp.tasks = mock_tasks
    
    return {
        'mediapipe': mock_mp,
        'mediapipe.tasks': mock_tasks,
        'mediapipe.tasks.python': mock_python,
        'mediapipe.tasks.python.vision': mock_vision,
        'mediapipe.tasks.vision': mock_vision,
        '_mock_detector': mock_detector,
        '_mock_result': mock_result,
        '_mock_face_landmarker_cls': mock_face_landmarker_cls,
    }

# Aplicar mocks de mediapipe inmediatamente
_MEDIAPIPE_MOCKS = _setup_mediapipe_mocks()
sys.modules.update(_MEDIAPIPE_MOCKS)

# Mocks adicionales para imports más específicos
sys.modules['mediapipe.tasks.python.core'] = MagicMock()
sys.modules['mediapipe.tasks.python.core.base_options'] = MagicMock()
sys.modules['mediapipe.tasks.python.core.base_options'].BaseOptions = MagicMock()


@pytest.fixture(scope="session")
def project_root():
    """Retorna el directorio raíz del proyecto."""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def src_path(project_root):
    """Retorna el directorio src del proyecto."""
    return project_root / "src"


@pytest.fixture(scope="session")
def test_fixtures(project_root):
    """Retorna el directorio de fixtures."""
    return project_root / "tests" / "fixtures"


@pytest.fixture
def temp_dir(tmp_path):
    """Crea un directorio temporal para tests."""
    return tmp_path


@pytest.fixture
def sample_vocabulario():
    """Retorna un vocabulario de ejemplo para tests."""
    return {
        "categorias": [
            {
                "nombre": "Necesidades Básicas",
                "color": "#FF5733",
                "frases": [
                    "Tengo sed",
                    "Tengo hambre",
                    "Necesito ir al baño",
                    "Tengo frío"
                ]
            },
            {
                "nombre": "Saludos",
                "color": "#33FF57",
                "frases": [
                    "Hola",
                    "Buenos días",
                    "¿Cómo estás?",
                    "Chau"
                ]
            }
        ]
    }


@pytest.fixture
def vocab_file(temp_dir, sample_vocabulario):
    """Crea un archivo de vocabulario temporal."""
    vocab_path = temp_dir / "vocabulario.json"
    with open(vocab_path, 'w', encoding='utf-8') as f:
        json.dump(sample_vocabulario, f, ensure_ascii=False)
    return vocab_path


@pytest.fixture
def mock_cv2():
    """Mock de cv2 para tests sin cámara."""
    mock = MagicMock()
    
    # Simular VideoCapture
    mock_cap = MagicMock()
    mock_cap.isOpened.return_value = True
    mock_cap.read.return_value = (True, MagicMock())  # ret, frame
    mock.VideoCapture.return_value = mock_cap
    
    # Constantes de cv2
    mock.CAP_PROP_FRAME_WIDTH = 3
    mock.CAP_PROP_FRAME_HEIGHT = 4
    mock.CAP_PROP_FPS = 5
    mock.COLOR_BGR2RGB = 4
    mock.INTER_LINEAR = 1
    
    with patch('cv2.VideoCapture', return_value=mock_cap):
        with patch('cv2.cvtColor', return_value=MagicMock()):
            with patch('cv2.flip', return_value=MagicMock()):
                yield mock


@pytest.fixture
def mock_mediapipe_face_landmarks():
    """Crea landmarks faciales mock para simulación."""
    class MockLandmark:
        def __init__(self, x, y, z=0, visibility=1):
            self.x = x
            self.y = y
            self.z = z
            self.visibility = visibility
    
    # Crear 468 landmarks (estándar MediaPipe Face Mesh)
    landmarks = []
    for i in range(468):
        # Ojos: índices específicos
        if i in [33, 160, 158, 133, 153, 144]:  # Ojo derecho
            y = 0.3 + (0.01 if i in [158, 160] else 0)
        elif i in [362, 385, 387, 263, 373, 380]:  # Ojo izquierdo
            y = 0.3 + (0.01 if i in [385, 387] else 0)
        else:
            y = 0.5
        landmarks.append(MockLandmark(x=(i % 22) / 22, y=y, z=0))
    
    return landmarks


@pytest.fixture
def mock_mediapipe(mock_mediapipe_face_landmarks):
    """Mock de MediaPipe FaceLandmarker con landmarks configurables."""
    mock_landmarks = mock_mediapipe_face_landmarks
    
    # Mock del resultado
    mock_result = MagicMock()
    mock_result.face_landmarks = [mock_landmarks]
    
    # Actualizar el detector mock global
    mock_detector = _MEDIAPIPE_MOCKS['_mock_detector']
    mock_detector.detect.return_value = mock_result
    
    yield {
        'FaceLandmarker': _MEDIAPIPE_MOCKS['_mock_face_landmarker_cls'],
        'BaseOptions': sys.modules['mediapipe.tasks.python.vision'].BaseOptions,
        'FaceLandmarkerOptions': sys.modules['mediapipe.tasks.python.vision'].FaceLandmarkerOptions,
        'detector': mock_detector,
        'result': mock_result,
        'landmarks': mock_landmarks
    }


@pytest.fixture
def mock_gtts():
    """Mock de gTTS para tests sin internet."""
    mock_gtts_class = MagicMock()
    mock_tts = MagicMock()
    mock_gtts_class.return_value = mock_tts
    
    # Crear módulo mock de gtts
    mock_gtts_module = MagicMock()
    mock_gtts_module.gTTS = mock_gtts_class
    
    # Patch del import y del check de internet
    with patch.dict('sys.modules', {'gtts': mock_gtts_module}):
        with patch('urllib.request.urlopen', return_value=MagicMock()):
            yield mock_gtts_class


@pytest.fixture
def detector():
    """Crea un detector con mocks de mediapipe ya aplicados."""
    from detector import GestureDetector
    
    detector = GestureDetector(
        blink_threshold=0.25,
        double_blink_time=1.5,
        head_threshold=0.12,
        cooldown=0.3
    )
    
    return detector


@pytest.fixture(scope="session")
def qtapp():
    """Crea una aplicación Qt para tests (si está disponible)."""
    try:
        from PyQt6.QtWidgets import QApplication
        import sys
        
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        yield app
        
    except ImportError:
        yield None


@pytest.fixture
def mock_qt():
    """Mock de PyQt6 para tests sin GUI."""
    mock_qapp = MagicMock()
    mock_window = MagicMock()
    mock_button = MagicMock()
    mock_label = MagicMock()
    
    with patch('PyQt6.QtWidgets.QApplication') as mock_app:
        with patch('PyQt6.QtWidgets.QMainWindow') as mock_mw:
            with patch('PyQt6.QtWidgets.QPushButton') as mock_pb:
                with patch('PyQt6.QtWidgets.QLabel') as mock_lbl:
                    mock_app.instance.return_value = mock_qapp
                    mock_app.return_value = mock_qapp
                    mock_mw.return_value = mock_window
                    mock_pb.return_value = mock_button
                    mock_lbl.return_value = mock_label
                    
                    yield {
                        'QApplication': mock_app,
                        'QMainWindow': mock_mw,
                        'QPushButton': mock_pb,
                        'QLabel': mock_lbl,
                        'app_instance': mock_qapp,
                        'window_instance': mock_window,
                        'button_instance': mock_button
                    }


@pytest.fixture
def frame_mock():
    """Crea un frame mock para tests de procesamiento."""
    import numpy as np
    
    # Frame de 640x480 RGB
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Simular cara en el centro
    center_x, center_y = 320, 240
    cv2 = pytest.importorskip("cv2")
    
    # Dibujar óvalo para simular cara (si cv2 está disponible)
    try:
        cv2.ellipse(frame, (center_x, center_y), (100, 120), 0, 0, 360, (200, 180, 160), -1)
    except:
        pass
    
    return frame


@pytest.fixture
def voice_synth(temp_dir, mock_gtts):
    """Crea un sintetizador de voz con cache temporal."""
    from voice_cached import VoiceSynthesizer
    
    cache_dir = temp_dir / "voice_cache"
    voice = VoiceSynthesizer(
        language='es',
        slow=False,
        cache_dir=str(cache_dir)
    )
    
    yield voice
    
    # Cleanup
    voice.close()


# Marcadores personalizados
def pytest_configure(config):
    """Configura marcadores personalizados."""
    config.addinivalue_line("markers", "unit: Tests unitarios rápidos")
    config.addinivalue_line("markers", "integration: Tests de integración")
    config.addinivalue_line("markers", "slow: Tests lentos")
    config.addinivalue_line("markers", "accessibility: Tests de accesibilidad")
    config.addinivalue_line("markers", "hardware: Requieren hardware real")


def pytest_collection_modifyitems(config, items):
    """Modifica la colección de tests."""
    # Saltar tests de hardware por defecto
    if not config.getoption("--run-hardware"):
        skip_hardware = pytest.mark.skip(reason="Requiere --run-hardware")
        for item in items:
            if "hardware" in item.keywords:
                item.add_marker(skip_hardware)


def pytest_addoption(parser):
    """Añade opciones de línea de comandos."""
    parser.addoption(
        "--run-hardware",
        action="store_true",
        default=False,
        help="Ejecutar tests que requieren hardware real"
    )
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="Ejecutar tests lentos"
    )
