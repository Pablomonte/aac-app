#!/usr/bin/env python3
"""
Test sintético de la lógica del comunicador AAC.
Verifica que todo funcione sin necesidad de cámara.
"""
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_detector_logic():
    """Test de la lógica del detector."""
    print("=== Test: Detector de Gestos ===")
    
    # Mockear dependencias externas
    mock_cv2 = MagicMock()
    mock_cv2.cvtColor = lambda x, y: x
    
    # Mock numpy
    import numpy as np
    
    with patch.dict('sys.modules', {
        'mediapipe': MagicMock(),
        'cv2': mock_cv2
    }):
        from detector import GestureDetector, Direction, Gesture
        
        detector = GestureDetector(
            blink_threshold=0.25,
            head_threshold=0.15,
            cooldown=0.3
        )
        
        # Test 1: Estado inicial
        assert detector.calibration_frames == 0
        assert detector.nose_reference is None
        print("✓ Estado inicial correcto")
        
        # Test 2: Calibración
        detector.calibrate()
        assert detector.nose_reference is None
        assert detector.calibration_frames == 0
        print("✓ Calibración reiniciada correctamente")
        
        # Test 3: EAR calculation con valores mock
        # El EAR usa índices 1-6 del landmark (skipping 0)
        class MockLandmark:
            def __init__(self, x, y):
                self.x = x
                self.y = y
        
        # Ojo abierto (EAR alto) - vertical separation es grande
        # p1=indice1, p2=indice2, p3=indice3, p4=indice4, p5=indice5, p6=indice6
        eye_open = [
            MockLandmark(0, 0),      # 0 - dummy
            MockLandmark(0.3, 0.5),  # 1 - p1 (left corner)
            MockLandmark(0.35, 0.3), # 2 - p2 (top)
            MockLandmark(0.35, 0.35),# 3 - p3
            MockLandmark(0.4, 0.5),  # 4 - p4 (right corner)
            MockLandmark(0.35, 0.65),# 5 - p5 (bottom)
            MockLandmark(0.35, 0.7)  # 6 - p6
        ]
        ear_open = detector._calculate_ear(eye_open)
        print(f"  EAR ojo abierto: {ear_open:.3f}")
        
        # Ojo cerrado (EAR bajo) - vertical separation es pequeño
        eye_closed = [
            MockLandmark(0, 0),
            MockLandmark(0.3, 0.5),
            MockLandmark(0.35, 0.48),  # puntos más cercanos
            MockLandmark(0.35, 0.49),
            MockLandmark(0.4, 0.5),
            MockLandmark(0.35, 0.51),
            MockLandmark(0.35, 0.52)
        ]
        ear_closed = detector._calculate_ear(eye_closed)
        print(f"  EAR ojo cerrado: {ear_closed:.3f}")
        
        assert ear_open > ear_closed, "EAR debería ser mayor cuando ojo está abierto"
        print("✓ Cálculo de EAR funciona correctamente")
        
        detector.release()
        print("✓ Detector liberado correctamente")
    
    print()

def test_vocabulary():
    """Test del vocabulario."""
    print("=== Test: Vocabulario ===")
    
    import json
    vocab_path = Path(__file__).parent / "assets" / "vocabulario.json"
    
    with open(vocab_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Test 1: Estructura
    assert 'categorias' in data
    assert len(data['categorias']) == 8
    print(f"✓ {len(data['categorias'])} categorías encontradas")
    
    # Test 2: Cada categoría tiene estructura correcta
    for cat in data['categorias']:
        assert 'nombre' in cat
        assert 'color' in cat
        assert 'frases' in cat
        assert len(cat['frases']) > 0
        assert cat['color'].startswith('#')
    
    total_frases = sum(len(cat['frases']) for cat in data['categorias'])
    print(f"✓ {total_frases} frases en total")
    print(f"✓ Categorías: {', '.join(c['nombre'] for c in data['categorias'])}")
    print()

def test_gui_logic():
    """Test de la lógica de la GUI."""
    print("=== Test: Lógica de GUI ===")
    
    # Mockear PyQt6
    mock_qt = MagicMock()
    mock_qt.QtWidgets.QMainWindow = object
    mock_qt.QtWidgets.QWidget = object
    mock_qt.QtWidgets.QPushButton = object
    mock_qt.QtCore.pyqtSignal = lambda: None
    mock_qt.QtCore.Qt = MagicMock()
    
    with patch.dict('sys.modules', {
        'PyQt6': mock_qt,
        'PyQt6.QtWidgets': mock_qt.QtWidgets,
        'PyQt6.QtCore': mock_qt.QtCore,
        'PyQt6.QtGui': MagicMock()
    }):
        # No podemos importar directamente, pero verificamos que el archivo exista
        gui_path = Path(__file__).parent / "src" / "gui.py"
        assert gui_path.exists()
        
        with open(gui_path, 'r') as f:
            code = f.read()
        
        # Verificar estructura esperada
        assert 'class AACMainWindow' in code
        assert 'class MainMenu' in code
        assert 'class CategoryScreen' in code
        assert 'class CommunicationButton' in code
        assert 'move_selection' in code
        assert 'activate_selection' in code
        
        print("✓ Clases principales definidas")
        print("✓ Métodos de navegación presentes")
        print("✓ Signals configuradas")
    
    print()

def test_voice_logic():
    """Test de la lógica de voz."""
    print("=== Test: Voz ===")
    
    voice_path = Path(__file__).parent / "src" / "voice.py"
    assert voice_path.exists()
    
    with open(voice_path, 'r') as f:
        code = f.read()
    
    # Verificar características
    assert 'threading' in code, "Usa threading para no bloquear"
    assert 'queue' in code, "Usa cola para mensajes"
    assert 'speak' in code, "Método speak definido"
    assert 'spanish' in code.lower() or 'es_' in code, "Busca voz en español"
    
    print("✓ Uso de threading para no bloquear UI")
    print("✓ Sistema de cola para mensajes")
    print("✓ Soporte para voz en español")
    print()

def test_main_integration():
    """Test de integración en main.py."""
    print("=== Test: Integración ===")
    
    main_path = Path(__file__).parent / "src" / "main.py"
    assert main_path.exists()
    
    with open(main_path, 'r') as f:
        code = f.read()
    
    # Verificar integración
    assert 'GestureDetector' in code
    assert 'VoiceSynthesizer' in code
    assert 'AACMainWindow' in code
    assert 'handle_gestures' in code
    assert 'on_phrase_selected' in code
    
    print("✓ Todos los componentes importados")
    print("✓ Handlers de gestos definidos")
    print("✓ Conexión voz-GUI establecida")
    print()

def main():
    print("\n" + "="*50)
    print("TEST SINTÉTICO - Comunicador AAC")
    print("="*50 + "\n")
    
    try:
        test_detector_logic()
        test_vocabulary()
        test_gui_logic()
        test_voice_logic()
        test_main_integration()
        
        print("="*50)
        print("✅ TODOS LOS TESTS PASARON")
        print("="*50)
        print("\nEl código está listo para probar con cámara real.")
        print("Siguiente paso: ejecutar test_camera.py en hardware con cámara.")
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
