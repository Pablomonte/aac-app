"""
Comunicador AAC - Aplicación principal
Integra detector de gestos, interfaz gráfica y síntesis de voz.
Uso: python src/main.py [--debug]
"""
import sys
import signal
from pathlib import Path

import cv2
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

from detector import GestureDetector, Direction, Gesture
from gui import AACMainWindow
from voice import VoiceSynthesizer


class AACApp:
    def __init__(self, debug_mode=False):
        self.debug_mode = debug_mode
        self.app = QApplication(sys.argv)
        
        # Configurar señal de cierre limpio (Ctrl+C)
        signal.signal(signal.SIGINT, self.signal_handler)
        
        # Inicializar componentes
        print("Inicializando detector de gestos...")
        self.detector = GestureDetector(
            blink_threshold=0.25,
            head_threshold=0.15,
            cooldown=0.4
        )
        
        print("Inicializando síntesis de voz...")
        self.voice = VoiceSynthesizer(
            language='es',  # Código de idioma para gTTS
            slow=False      # Hablar a velocidad normal
        )
        
        print("Cargando interfaz...")
        vocab_path = Path(__file__).parent.parent / "assets" / "vocabulario.json"
        self.window = AACMainWindow(str(vocab_path))
        
        # Conectar señales
        self.window.phrase_selected.connect(self.on_phrase_selected)
        
        # Configurar cámara
        self.cap = None
        self.setup_camera()
        
        # Crear monitor de debug si está activado
        self.debug_monitor = None
        if self.debug_mode:
            from debug_monitor import DebugMonitor
            self.debug_monitor = DebugMonitor(self.detector)
            self.debug_monitor.show()
            print("✓ Monitor de debug activado")
        
        # Timer para procesar frames de cámara
        self.camera_timer = QTimer()
        self.camera_timer.timeout.connect(self.process_camera_frame)
        self.camera_timer.start(33)  # ~30 FPS
        
        # Timer para manejar señales del sistema
        self.signal_timer = QTimer()
        self.signal_timer.timeout.connect(lambda: None)
        self.signal_timer.start(100)
        
        print("\n=== Comunicador AAC iniciado ===")
        print("Controles:")
        print("- Mover cabeza izquierda/derecha: navegar")
        print("- Parpadear: seleccionar")
        print("- Doble parpadeo: volver atrás")
        print("- ESC: salir")
        if self.debug_mode:
            print("🔍 Modo DEBUG activado - Monitor visible")
        print("================================\n")
    
    def setup_camera(self):
        """Configura la cámara web."""
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Error: No se pudo abrir la cámara")
            print("Usando modo sin cámara (solo mouse)")
            self.cap = None
        else:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            print("Cámara iniciada correctamente")
    
    def process_camera_frame(self):
        """Procesa cada frame de la cámara."""
        if self.cap is None:
            return
        
        ret, frame = self.cap.read()
        if not ret:
            return
        
        # Procesar frame con detector
        frame, head_pose, gesture = self.detector.process_frame(frame)
        
        # Manejar gestos
        self.handle_gestures(head_pose, gesture)
        
        # Actualizar monitor de debug si está activo
        if self.debug_monitor:
            # Obtener valor EAR del detector (si está disponible)
            ear_value = getattr(self.detector, 'last_ear_value', 0.3)
            self.debug_monitor.update_frame(frame)
            self.debug_monitor.update_info(head_pose, gesture, ear_value)
    
    def handle_gestures(self, head_pose, gesture):
        """Maneja los gestos detectados."""
        # Movimiento de cabeza
        if head_pose.direction == Direction.LEFT:
            self.window.handle_head_left()
        elif head_pose.direction == Direction.RIGHT:
            self.window.handle_head_right()
        elif head_pose.direction == Direction.UP:
            self.window.handle_head_up()
        elif head_pose.direction == Direction.DOWN:
            self.window.handle_head_down()
        
        # Parpadeos
        if gesture == Gesture.BLINK:
            self.window.handle_blink()
        elif gesture == Gesture.DOUBLE_BLINK:
            self.window.show_main_menu()
    
    def on_phrase_selected(self, phrase):
        """Maneja selección de frase."""
        print(f"Frase seleccionada: {phrase}")
        self.voice.speak(phrase)
    
    def signal_handler(self, signum, frame):
        """Maneja señal de cierre."""
        print("\nCerrando aplicación...")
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
    # Verificar si se pasó el flag --debug
    debug_mode = "--debug" in sys.argv or "-d" in sys.argv
    
    app = AACApp(debug_mode=debug_mode)
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
