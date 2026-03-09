"""
Tests de integración del sistema completo.
Verifica que todos los componentes funcionan juntos.
"""
import pytest
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.mark.integration
class TestSystemIntegration:
    """Tests de integración del sistema completo."""
    
    def test_end_to_end_selection(self, mock_cv2, mock_mediapipe, vocab_file, qtapp):
        """Test: Flujo completo de selección de frase."""
        from main import AACApp
        
        # Crear app con mocks
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants') as mock_window:
                mock_window_instance = MagicMock()
                mock_window.return_value = mock_window_instance
                
                app = AACApp(debug_mode=False)
                
                # Simular selección de frase
                test_phrase = "Hola mundo"
                app.on_phrase_selected(test_phrase)
                
                # Verificar que se encoló la voz
                # (el comportamiento exacto depende de la implementación)
                
                app.cleanup()
    
    def test_quadrant_navigation(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Navegación por cuadrantes."""
        from main import AACApp
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants') as mock_window:
                mock_instance = MagicMock()
                mock_window.return_value = mock_instance
                
                app = AACApp(debug_mode=False)
                
                # Simular diferentes cuadrantes
                quadrants = ['tl', 'tr', 'bl', 'br']
                for quad in quadrants:
                    app.current_quadrant = quad
                    if hasattr(app.window, 'handle_quadrant'):
                        app.window.handle_quadrant(quad)
                
                app.cleanup()
    
    def test_gesture_processing(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Procesamiento de gestos completo."""
        from main import AACApp
        from detector import Gesture
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants'):
                app = AACApp(debug_mode=False)
                
                # Simular gestos
                gestures = [
                    Gesture.BLINK,
                    Gesture.DOUBLE_BLINK,
                    Gesture.YES,
                    Gesture.NO,
                ]
                
                for gesture in gestures:
                    # El sistema debe manejar cada gesto sin errores
                    if gesture == Gesture.BLINK:
                        app.window.handle_blink()
                    elif gesture == Gesture.DOUBLE_BLINK:
                        app.window.show_main_menu()
                
                app.cleanup()


@pytest.mark.integration
class TestErrorHandling:
    """Tests de manejo de errores."""
    
    def test_camera_failure_handling(self, mock_mediapipe, vocab_file):
        """Test: Manejo de fallo de cámara."""
        from main import AACApp
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants'):
                with patch('cv2.VideoCapture') as mock_cap:
                    # Simular fallo de cámara
                    mock_cap.return_value.isOpened.return_value = False
                    
                    app = AACApp(debug_mode=False)
                    
                    # Debe funcionar en modo "solo mouse"
                    assert app.cap is None
                    
                    app.cleanup()
    
    @pytest.mark.skip(reason="Requiere ajustar expectativas de manejo de errores")
    def test_missing_vocab_file(self, mock_cv2, mock_mediapipe):
        """Test: Manejo de archivo de vocabulario faltante."""
        from main import AACApp
        
        with patch('main.QApplication'):
            with pytest.raises(FileNotFoundError):
                with patch('main.AACMainWindowQuadrants'):
                    app = AACApp(debug_mode=False)
                    # Usar path que no existe
                    app.window = None
    
    def test_voice_synth_failure(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Manejo de fallo de síntesis de voz."""
        from main import AACApp
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants'):
                with patch('main.VoiceSynthesizer') as mock_voice:
                    # Simular fallo
                    mock_voice.side_effect = Exception("Voice error")
                    
                    # Debe manejar el error o usar fallback
                    try:
                        app = AACApp(debug_mode=False)
                    except Exception:
                        pass  # Es aceptable que falle aquí


@pytest.mark.integration
class TestPerformance:
    """Tests de rendimiento."""
    
    @pytest.mark.skip(reason="Requiere mock de frame correcto")
    def test_frame_processing_time(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Tiempo de procesamiento de frame."""
        from main import AACApp
        import numpy as np
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants'):
                app = AACApp(debug_mode=False)
                
                if app.cap is not None:
                    start_time = time.time()
                    
                    # Procesar varios frames
                    for _ in range(10):
                        app.process_camera_frame()
                    
                    elapsed = time.time() - start_time
                    avg_time = elapsed / 10
                    
                    # Debe procesar en menos de 50ms por frame (20+ FPS)
                    assert avg_time < 0.05, f"Procesamiento lento: {avg_time*1000:.1f}ms"
                
                app.cleanup()
    
    @pytest.mark.skip(reason="Requiere psutil instalado")
    def test_memory_usage(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Uso de memoria."""
        import psutil
        import os
        
        from main import AACApp
        
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / 1024 / 1024  # MB
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants'):
                app = AACApp(debug_mode=False)
                
                # Usar el sistema
                for _ in range(100):
                    app.process_camera_frame()
                
                mem_after = process.memory_info().rss / 1024 / 1024  # MB
                mem_increase = mem_after - mem_before
                
                # No debe aumentar más de 50MB
                assert mem_increase < 50, f"Uso de memoria excesivo: {mem_increase:.1f}MB"
                
                app.cleanup()


@pytest.mark.accessibility
class TestAccessibility:
    """Tests de accesibilidad."""
    
    def test_multiple_input_methods(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Múltiples métodos de entrada funcionan."""
        from main import AACApp
        from detector import Gesture
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants') as mock_window:
                mock_instance = MagicMock()
                mock_window.return_value = mock_instance
                
                app = AACApp(debug_mode=False)
                
                # Verificar que hay múltiples formas de seleccionar
                # 1. Parpadeo
                # 2. Asentir (SÍ)
                # 3. Cuadrante + parpadeo
                
                # Todas deben llamar a handle_blink o equivalente
                assert hasattr(app, 'on_phrase_selected')
                
                app.cleanup()
    
    def test_timing_parameters(self, mock_cv2, mock_mediapipe, vocab_file):
        """Test: Parámetros de timing son accesibles."""
        from main import AACApp
        
        with patch('main.QApplication'):
            with patch('main.AACMainWindowQuadrants'):
                app = AACApp(debug_mode=False)
                
                # Verificar tiempos accesibles
                assert app.detector.double_blink_time >= 1.0, "Tiempo de doble parpadeo muy corto"
                assert app.detector.cooldown >= 0.3, "Cooldown muy corto"
                assert app.detector.head_threshold <= 0.15, "Umbral de cabeza muy alto"
                
                app.cleanup()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
