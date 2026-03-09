"""
Monitor de Debug para el Comunicador AAC.
Muestra en tiempo real qué está detectando el sistema:
- Video de la cámara con landmarks
- Valores de EAR (parpadeos)
- Dirección de la cabeza
- Gestos detectados
"""
import cv2
import numpy as np
from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QImage, QPixmap, QFont

class DebugMonitor(QMainWindow):
    """Ventana de debug que muestra qué detecta el sistema."""
    
    def __init__(self, detector):
        super().__init__()
        self.detector = detector
        self.setWindowTitle("🔍 Monitor de Debug - AAC")
        self.setGeometry(50, 50, 800, 600)
        
        # Widget central
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        
        # Panel izquierdo: Video
        video_panel = QWidget()
        video_layout = QVBoxLayout(video_panel)
        
        self.video_label = QLabel("Esperando video...")
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("background-color: black; color: white; font-size: 14px;")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        video_layout.addWidget(self.video_label)
        
        layout.addWidget(video_panel)
        
        # Panel derecho: Información
        info_panel = QWidget()
        info_panel.setMaximumWidth(250)
        info_layout = QVBoxLayout(info_panel)
        
        # Título
        title = QLabel("📊 Datos de Detección")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        info_layout.addWidget(title)
        
        # EAR (parpadeos)
        ear_title = QLabel("👁️ Parpadeos (EAR)")
        ear_title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        info_layout.addWidget(ear_title)
        
        self.ear_label = QLabel("EAR: --")
        self.ear_label.setStyleSheet("background-color: #f0f0f0; padding: 10px; border-radius: 5px;")
        info_layout.addWidget(self.ear_label)
        
        self.ear_bar = QLabel("█" * 20)
        self.ear_bar.setStyleSheet("color: green; font-family: monospace;")
        info_layout.addWidget(self.ear_bar)
        
        # Umbral de parpadeo
        self.blink_status = QLabel("Estado: Ojos abiertos")
        self.blink_status.setStyleSheet("color: green; font-weight: bold;")
        info_layout.addWidget(self.blink_status)
        
        info_layout.addSpacing(20)
        
        # Dirección de cabeza
        head_title = QLabel("🔄 Cabeza")
        head_title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        info_layout.addWidget(head_title)
        
        self.head_direction = QLabel("Dirección: Centrada")
        self.head_direction.setStyleSheet("background-color: #f0f0f0; padding: 10px; border-radius: 5px;")
        info_layout.addWidget(self.head_direction)
        
        self.head_offset = QLabel("Offset X: 0.00\nOffset Y: 0.00")
        info_layout.addWidget(self.head_offset)
        
        info_layout.addSpacing(20)
        
        # Gestos detectados
        gesture_title = QLabel("✋ Gestos")
        gesture_title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        info_layout.addWidget(gesture_title)
        
        self.gesture_label = QLabel("Ninguno")
        self.gesture_label.setStyleSheet("background-color: #fff3cd; padding: 10px; border-radius: 5px; font-weight: bold;")
        info_layout.addWidget(self.gesture_label)
        
        # Contador de parpadeos
        self.blink_count = QLabel("Parpadeos: 0")
        info_layout.addWidget(self.blink_count)
        
        info_layout.addStretch()
        
        # Instrucciones
        help_text = QLabel("💡 Tips:\n• EAR < 0.25 = Parpadeo\n• Mover cabeza para navegar\n• 2 parpadeos = Volver")
        help_text.setStyleSheet("color: gray; font-size: 10px;")
        info_layout.addWidget(help_text)
        
        layout.addWidget(info_panel)
        
        # Variables para tracking
        self.frame_count = 0
        self.blinks_detected = 0
        self.last_gesture = None
        
        # Timer para actualizar
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.timer.start(33)  # ~30 FPS
    
    def update_frame(self, frame):
        """Actualiza el frame de video."""
        # Convertir BGR a RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Convertir a QImage
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        
        # Escalar si es necesario
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(640, 480, Qt.AspectRatioMode.KeepAspectRatio)
        
        self.video_label.setPixmap(scaled_pixmap)
    
    def update_info(self, head_pose, gesture, ear_value=0.3):
        """Actualiza la información de detección."""
        # Actualizar EAR
        self.ear_label.setText(f"EAR: {ear_value:.3f}")
        
        # Barra visual de EAR
        bar_length = int((1 - ear_value) * 20)  # Invertido: ojo cerrado = barra llena
        bar_color = "red" if ear_value < 0.25 else "green"
        self.ear_bar.setText("█" * bar_length + "░" * (20 - bar_length))
        self.ear_bar.setStyleSheet(f"color: {bar_color}; font-family: monospace;")
        
        # Estado de ojos
        if ear_value < 0.25:
            self.blink_status.setText("Estado: OJOS CERRADOS ⚠️")
            self.blink_status.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.blink_status.setText("Estado: Ojos abiertos")
            self.blink_status.setStyleSheet("color: green; font-weight: bold;")
        
        # Dirección de cabeza
        direction = head_pose.direction.value
        self.head_direction.setText(f"Dirección: {direction.upper()}")
        
        # Color según dirección
        if direction == "none":
            self.head_direction.setStyleSheet("background-color: #90EE90; padding: 10px; border-radius: 5px;")
        else:
            self.head_direction.setStyleSheet("background-color: #FFD700; padding: 10px; border-radius: 5px;")
        
        # Offset
        self.head_offset.setText(f"Offset X: {head_pose.x_offset:+.2f}\nOffset Y: {head_pose.y_offset:+.2f}")
        
        # Gestos
        if gesture.value != "none":
            # Iconos para diferentes gestos
            icons = {
                "blink": "👁️",
                "double_blink": "👁️👁️",
                "yes": "👍 SÍ",
                "no": "👎 NO"
            }
            icon = icons.get(gesture.value, "🎯")
            self.gesture_label.setText(f"{icon} {gesture.value.upper()}")
            self.gesture_label.setStyleSheet("background-color: #ff6b6b; color: white; padding: 10px; border-radius: 5px; font-weight: bold;")
            
            if gesture.value == "blink":
                self.blinks_detected += 1
                self.blink_count.setText(f"Parpadeos: {self.blinks_detected}")
        else:
            self.gesture_label.setText("Ninguno")
            self.gesture_label.setStyleSheet("background-color: #fff3cd; padding: 10px; border-radius: 5px; font-weight: bold;")
    
    def update_display(self):
        """Placeholder - será llamado desde main.py"""
        pass
