"""
Comunicador AAC - Versión Cuadrantes (Más Accesible)
Navegación por 4 zonas grandes en lugar de grilla fina.
"""
import sys
import signal
from pathlib import Path

import cv2
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

# Usar la versión de cuadrantes
try:
    from gui_cuadrantes import AACMainWindowQuadrants
except ImportError:
    from gui import AACMainWindow as AACMainWindowQuadrants

from detector import GestureDetector, Direction, Gesture
from voice_cached import VoiceSynthesizer


class AACApp:
    def __init__(self, debug_mode=False):
        self.debug_mode = debug_mode
        self.app = QApplication(sys.argv)
        
        signal.signal(signal.SIGINT, self.signal_handler)
        
        print("Inicializando detector de gestos (modo cuadrantes)...")
        self.detector = GestureDetector(
            blink_threshold=0.25,
            head_threshold=0.12,      # Umbral más bajo para facilitar selección
            cooldown=0.5,             # Más tiempo entre selecciones
            double_blink_time=1.5     # Tiempo para doble parpadeo (1.5 segundos)
        )
        
        print("Inicializando síntesis de voz...")
        self.voice = VoiceSynthesizer(
            language='es',
            slow=False
        )
        
        # Precargar vocabulario si se pasa el flag
        if "--precache" in sys.argv:
            print("\n📥 Precargando vocabulario...")
            vocab_path = Path(__file__).parent.parent / "assets" / "vocabulario.json"
            self.voice.precache_vocabulary(str(vocab_path))
        
        print("Cargando interfaz por cuadrantes...")
        vocab_path = Path(__file__).parent.parent / "assets" / "vocabulario.json"
        self.window = AACMainWindowQuadrants(str(vocab_path))
        
        self.window.phrase_selected.connect(self.on_phrase_selected)
        
        self.cap = None
        self.setup_camera()
        
        # Monitor de debug opcional
        self.debug_monitor = None
        if self.debug_mode:
            try:
                from debug_monitor import DebugMonitor
                self.debug_monitor = DebugMonitor(self.detector)
                self.debug_monitor.show()
                print("✓ Monitor de debug activado")
            except Exception as e:
                print(f"⚠ No se pudo iniciar monitor: {e}")
        
        # Timer para procesar frames
        self.camera_timer = QTimer()
        self.camera_timer.timeout.connect(self.process_camera_frame)
        self.camera_timer.start(33)  # ~30 FPS
        
        # Timer para señales
        self.signal_timer = QTimer()
        self.signal_timer.timeout.connect(lambda: None)
        self.signal_timer.start(100)
        
        self.current_quadrant = None
        self.quadrant_start_time = None
        self.QUADRANT_HOLD_TIME = 0.3  # Tiempo para confirmar selección de cuadrante
        
        print("\n" + "="*60)
        print("🎯 COMUNICADOR AAC - MODO CUADRANTES")
        print("="*60)
        print("Navegación:")
        print("  ↖ Arriba + Izquierda  = Cuadrante 1 (Superior Izq)")
        print("  ↗ Arriba + Derecha    = Cuadrante 2 (Superior Der)")
        print("  ↙ Abajo + Izquierda   = Cuadrante 3 (Inferior Izq)")
        print("  ↘ Abajo + Derecha     = Cuadrante 4 (Inferior Der)")
        print("\nAcciones:")
        print("  👁️ Parpadear          = Seleccionar")
        print("  👁️👁️ Doble parpadeo   = Volver al menú")
        print("  👍 Asentir (SÍ)        = Seleccionar")
        print("  👎 Negar (NO)          = Volver al menú")
        print("\n💡 Voz:")
        print("  • Frases precargadas = Funcionan offline")
        print("  • Frases nuevas = Requieren internet (se guardan en caché)")
        print("  • Precargar todo: python src/main.py --precache")
        print("="*60 + "\n")
    
    def setup_camera(self):
        """Configura la cámara web."""
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("⚠ No se pudo abrir la cámara - Modo mouse solo")
            self.cap = None
        else:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            print("✓ Cámara iniciada")
    
    def get_quadrant(self, head_pose):
        """
        Determina el cuadrante basado en la dirección de la cabeza.
        
        Returns:
            str: 'tl' (top-left), 'tr' (top-right), 'bl' (bottom-left), 
                 'br' (bottom-right), o None
        """
        x = head_pose.x_offset
        y = head_pose.y_offset
        
        # Umbral para considerar que hay movimiento significativo
        threshold = 0.08
        
        # Si está cerca del centro, no hay cuadrante seleccionado
        if abs(x) < threshold and abs(y) < threshold:
            return None
        
        # Determinar cuadrante
        if y < 0:  # Arriba
            if x < 0:
                return 'tl'  # Top-left
            else:
                return 'tr'  # Top-right
        else:  # Abajo
            if x < 0:
                return 'bl'  # Bottom-left
            else:
                return 'br'  # Bottom-right
    
    def process_camera_frame(self):
        """Procesa cada frame y maneja navegación por cuadrantes."""
        if self.cap is None:
            return
        
        ret, frame = self.cap.read()
        if not ret:
            return
        
        # Procesar con detector
        frame, head_pose, gesture = self.detector.process_frame(frame)
        
        # Determinar cuadrante actual
        quadrant = self.get_quadrant(head_pose)
        
        # Manejar cambio de cuadrante con hysteresis (anti-rebote)
        current_time = cv2.getTickCount() / cv2.getTickFrequency()
        
        if quadrant != self.current_quadrant:
            # Cambio de cuadrante
            if self.current_quadrant is not None:
                # Salimos del cuadrante anterior
                pass
            
            self.current_quadrant = quadrant
            self.quadrant_start_time = current_time
            
            # Actualizar UI
            if hasattr(self.window, 'handle_quadrant'):
                self.window.handle_quadrant(quadrant)
        
        # Manejar gestos
        if gesture == Gesture.BLINK:
            # Parpadeo simple = seleccionar
            if hasattr(self.window, 'handle_blink'):
                self.window.handle_blink()
            
            # Feedback auditivo opcional
            # self.voice.speak("Seleccionado", priority=True)
            
        elif gesture == Gesture.DOUBLE_BLINK:
            # Doble parpadeo = volver
            self.window.show_main_menu()
            
        elif gesture == Gesture.YES:
            # Asentir (SÍ) = Seleccionar (alternativa al parpadeo)
            print("👍 Gesto SÍ detectado - Seleccionando")
            if hasattr(self.window, 'handle_blink'):
                self.window.handle_blink()
            self.voice.speak("Sí", priority=True)
            
        elif gesture == Gesture.NO:
            # Negar (NO) = Volver al menú (alternativa al doble parpadeo)
            print("👎 Gesto NO detectado - Volviendo")
            self.window.show_main_menu()
            self.voice.speak("No", priority=True)
        
        # Actualizar monitor de debug
        if self.debug_monitor:
            ear_value = getattr(self.detector, 'last_ear_value', 0.3)
            self.debug_monitor.update_frame(frame)
            self.debug_monitor.update_info(head_pose, gesture, ear_value)
            
            # Mostrar cuadrante actual en el monitor
            if quadrant:
                quad_names = {
                    'tl': 'Arriba-Izquierda',
                    'tr': 'Arriba-Derecha', 
                    'bl': 'Abajo-Izquierda',
                    'br': 'Abajo-Derecha'
                }
                # Podríamos agregar esto al monitor
    
    def on_phrase_selected(self, phrase):
        """Maneja selección de frase."""
        print(f"🗣️ Frase: {phrase}")
        self.voice.speak(phrase)
    
    def signal_handler(self, signum, frame):
        """Maneja Ctrl+C."""
        print("\n👋 Cerrando...")
        self.cleanup()
        sys.exit(0)
    
    def cleanup(self):
        """Limpia recursos."""
        if self.cap:
            self.cap.release()
        self.detector.release()
        self.voice.close()
        cv2.destroyAllWindows()
    
    def run(self):
        """Inicia la aplicación."""
        self.window.show()
        try:
            return self.app.exec()
        finally:
            self.cleanup()


def main():
    debug_mode = "--debug" in sys.argv or "-d" in sys.argv
    
    app = AACApp(debug_mode=debug_mode)
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
