"""
Detector de gestos faciales y de cabeza usando MediaPipe.
Detecta dirección de cabeza y parpadeos.
Compatible con MediaPipe 0.10+
"""
import cv2
import mediapipe as mp
import numpy as np
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Callable
import time

class Direction(Enum):
    NONE = "none"
    LEFT = "left"
    RIGHT = "right"
    UP = "up"
    DOWN = "down"

class Gesture(Enum):
    NONE = "none"
    BLINK = "blink"
    DOUBLE_BLINK = "double_blink"
    YES = "yes"  # Asentir
    NO = "no"    # Negar con la cabeza

@dataclass
class HeadPose:
    direction: Direction
    intensity: float  # 0.0 a 1.0
    x_offset: float   # -1.0 (izq) a 1.0 (der)
    y_offset: float   # -1.0 (arriba) a 1.0 (abajo)

class GestureDetector:
    def __init__(self, 
                 blink_threshold=0.25,
                 double_blink_time=1.2,  # Aumentado de 0.5 a 1.2 segundos
                 head_threshold=0.15,
                 cooldown=0.3):
        """
        Args:
            blink_threshold: Umbral EAR para detectar parpadeo (más bajo = más sensible)
            double_blink_time: Tiempo máximo entre parpadeos para considerarlo doble
            head_threshold: Umbral de movimiento de cabeza (0-1)
            cooldown: Tiempo de espera entre gestos (segundos)
        """
        self.blink_threshold = blink_threshold
        self.double_blink_time = double_blink_time
        self.head_threshold = head_threshold
        self.cooldown = cooldown
        
        # Inicializar MediaPipe Face Landmarker (nueva API 0.10+)
        self._setup_face_landmarker()
        
        # Estado
        self.last_gesture_time = 0
        self.last_blink_time = 0
        self.blink_count = 0
        self.is_blinking = False
        self.eyes_closed = False
        self.last_ear_value = 0.3  # Para monitor de debug
        
        # Referencias para cálculo de cabeza
        self.nose_reference = None
        self.calibration_frames = 0
        
        # Historial de movimientos para detectar SÍ/NO (asentir/negar)
        self.head_history = []  # Lista de (timestamp, x_offset, y_offset)
        self.head_history_max = 30  # Guardar últimos 30 frames (~1 segundo)
        self.yes_no_cooldown = 0
        
        # Callbacks
        self.on_gesture: Optional[Callable] = None
        self.on_head_move: Optional[Callable] = None
        self.on_yes_no: Optional[Callable] = None  # Nuevo callback para sí/no
    
    def _setup_face_landmarker(self):
        """Configura el FaceLandmarker de MediaPipe."""
        from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions, RunningMode
        from mediapipe.tasks.python.core.base_options import BaseOptions
        
        # Crear opciones
        options = FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self._get_model_path()),
            running_mode=RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False
        )
        
        self.face_landmarker = FaceLandmarker.create_from_options(options)
    
    def _get_model_path(self):
        """Obtiene la ruta al modelo face_landmarker.task."""
        from pathlib import Path
        # Buscar en el directorio models relativo al proyecto
        model_path = Path(__file__).parent.parent / "models" / "face_landmarker.task"
        if model_path.exists():
            return str(model_path)
        # Si no existe, usar el modelo de mediapipe si está disponible
        import mediapipe as mp
        mp_path = Path(mp.__file__).parent
        alternative_paths = [
            mp_path / "face_landmarker.task",
            mp_path / "models" / "face_landmarker.task",
        ]
        for path in alternative_paths:
            if path.exists():
                return str(path)
        raise FileNotFoundError("No se encontró el modelo face_landmarker.task")
    
    def _calculate_ear(self, eye_landmarks):
        """Calcula Eye Aspect Ratio para detectar parpadeo."""
        if len(eye_landmarks) < 6:
            return 0.3  # Valor neutral si no hay suficientes puntos
        
        # Puntos del ojo (6 puntos: 0-5)
        # 0,3 = esquinas horizontales
        # 1,2 = parte superior
        # 4,5 = parte inferior
        p0 = np.array([eye_landmarks[0].x, eye_landmarks[0].y])
        p1 = np.array([eye_landmarks[1].x, eye_landmarks[1].y])
        p2 = np.array([eye_landmarks[2].x, eye_landmarks[2].y])
        p3 = np.array([eye_landmarks[3].x, eye_landmarks[3].y])
        p4 = np.array([eye_landmarks[4].x, eye_landmarks[4].y])
        p5 = np.array([eye_landmarks[5].x, eye_landmarks[5].y])
        
        # Distancias verticales (superior a inferior)
        v1 = np.linalg.norm(p1 - p5)
        v2 = np.linalg.norm(p2 - p4)
        
        # Distancia horizontal
        h = np.linalg.norm(p0 - p3)
        
        if h == 0:
            return 1.0
        
        ear = (v1 + v2) / (2.0 * h)
        return ear
    
    def _get_head_pose(self, face_landmarks, image_shape):
        """Calcula la dirección de la cabeza."""
        num_landmarks = len(face_landmarks)
        
        # Puntos clave (adaptados según el modelo)
        # Nariz: índice 1 en modelo 468, proporcional en otros
        nose_idx = min(1, num_landmarks - 1)
        left_ear_idx = min(234, num_landmarks - 1)
        right_ear_idx = min(454, num_landmarks - 1)
        
        nose = np.array([face_landmarks[nose_idx].x, face_landmarks[nose_idx].y])
        left_ear = np.array([face_landmarks[left_ear_idx].x, face_landmarks[left_ear_idx].y])
        right_ear = np.array([face_landmarks[right_ear_idx].x, face_landmarks[right_ear_idx].y])
        
        # Centro de la cara
        face_center = (left_ear + right_ear) / 2
        
        # Calibración inicial
        if self.calibration_frames < 30:
            if self.nose_reference is None:
                self.nose_reference = nose.copy()
            else:
                self.nose_reference = self.nose_reference * 0.9 + nose * 0.1
            self.calibration_frames += 1
            return HeadPose(Direction.NONE, 0, 0, 0)
        
        # Calcular offset respecto a la referencia
        x_offset = (nose[0] - self.nose_reference[0]) * 2  # Normalizar
        y_offset = (nose[1] - self.nose_reference[1]) * 2
        
        # Determinar dirección
        direction = Direction.NONE
        intensity = 0.0
        
        if abs(x_offset) > abs(y_offset):
            if x_offset < -self.head_threshold:
                direction = Direction.LEFT
                intensity = min(abs(x_offset) / 0.3, 1.0)
            elif x_offset > self.head_threshold:
                direction = Direction.RIGHT
                intensity = min(abs(x_offset) / 0.3, 1.0)
        else:
            if y_offset < -self.head_threshold:
                direction = Direction.UP
                intensity = min(abs(y_offset) / 0.2, 1.0)
            elif y_offset > self.head_threshold:
                direction = Direction.DOWN
                intensity = min(abs(y_offset) / 0.2, 1.0)
        
        return HeadPose(direction, intensity, x_offset, y_offset)
    
    def process_frame(self, frame):
        """
        Procesa un frame y detecta gestos.
        
        Returns:
            tuple: (frame_anotado, head_pose, gesture)
        """
        current_time = time.time()
        
        # Convertir BGR a RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Crear objeto Image de MediaPipe
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Procesar
        timestamp_ms = int(current_time * 1000)
        detection_result = self.face_landmarker.detect_for_video(mp_image, timestamp_ms)
        
        head_pose = HeadPose(Direction.NONE, 0, 0, 0)
        gesture = Gesture.NONE
        
        if detection_result.face_landmarks:
            face_landmarks = detection_result.face_landmarks[0]
            
            # Detectar dirección de cabeza
            head_pose = self._get_head_pose(face_landmarks, frame.shape)
            
            # Actualizar historial para detección de SÍ/NO
            self._update_head_history(current_time, head_pose)
            
            # Detectar gesto SÍ/NO (asentir/negar)
            yes_no_gesture = self._detect_yes_no(current_time)
            if yes_no_gesture != Gesture.NONE:
                gesture = yes_no_gesture
            
            # Detectar parpadeo usando puntos de ojos
            # Los índices varían según el modelo de MediaPipe
            # FaceLandmarker 0.10 usa 478 landmarks
            num_landmarks = len(face_landmarks)
            
            # Usar índices seguros basados en el modelo
            if num_landmarks >= 468:
                # Modelo completo (468+ landmarks)
                # Ojo izquierdo: 362, 385, 387, 263, 373, 380
                # Ojo derecho: 33, 160, 158, 133, 153, 144
                left_eye_indices = [362, 385, 387, 263, 373, 380]
                right_eye_indices = [33, 160, 158, 133, 153, 144]
            else:
                # Fallback: usar primeros landmarks disponibles
                # Estimar posición de ojos basado en distribución facial
                left_eye_indices = [min(33 + i, num_landmarks-1) for i in range(6)]
                right_eye_indices = [min(263 + i, num_landmarks-1) for i in range(6)]
            
            # Verificar índices válidos
            left_eye = [face_landmarks[i] for i in left_eye_indices if i < num_landmarks]
            right_eye = [face_landmarks[i] for i in right_eye_indices if i < num_landmarks]
            
            if len(left_eye) == 6 and len(right_eye) == 6:
                left_ear = self._calculate_ear(left_eye)
                right_ear = self._calculate_ear(right_eye)
            else:
                left_ear = 0.3
                right_ear = 0.3
            avg_ear = (left_ear + right_ear) / 2.0
            self.last_ear_value = avg_ear  # Guardar para debug
            
            # Detectar parpadeo
            if avg_ear < self.blink_threshold:
                if not self.eyes_closed:
                    self.eyes_closed = True
                    self.is_blinking = True
            else:
                if self.eyes_closed:
                    # Parpadeo completado
                    self.eyes_closed = False
                    
                    if current_time - self.last_gesture_time > self.cooldown:
                        # Verificar si es doble parpadeo
                        if current_time - self.last_blink_time < self.double_blink_time:
                            gesture = Gesture.DOUBLE_BLINK
                            self.blink_count = 0
                        else:
                            gesture = Gesture.BLINK
                            self.blink_count = 1
                        
                        self.last_blink_time = current_time
                        self.last_gesture_time = current_time
            
            # Dibujar landmarks para debug/visualización
            self._draw_debug_info(frame, face_landmarks, head_pose, avg_ear, gesture)
        
        return frame, head_pose, gesture
    
    def _draw_debug_info(self, frame, face_landmarks, head_pose, ear, gesture):
        """Dibuja información de debug en el frame."""
        h, w = frame.shape[:2]
        num_landmarks = len(face_landmarks)
        
        # Dibujar landmarks clave (adaptados según modelo)
        key_points = [min(i, num_landmarks-1) for i in [1, 33, 133, 362, 263, 234, 454]]
        for idx in key_points:
            if idx < num_landmarks:
                x = int(face_landmarks[idx].x * w)
                y = int(face_landmarks[idx].y * h)
                cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
        
        # Mostrar dirección
        dir_text = f"Cabeza: {head_pose.direction.value}"
        cv2.putText(frame, dir_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Mostrar EAR
        ear_text = f"Ojos: {ear:.2f}"
        cv2.putText(frame, ear_text, (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Mostrar gesto
        if gesture != Gesture.NONE:
            gesture_text = f"GESTO: {gesture.value.upper()}"
            cv2.putText(frame, gesture_text, (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)
    
    def _update_head_history(self, timestamp, head_pose):
        """Actualiza el historial de posiciones de cabeza."""
        self.head_history.append((timestamp, head_pose.x_offset, head_pose.y_offset))
        # Mantener solo los últimos N frames
        if len(self.head_history) > self.head_history_max:
            self.head_history.pop(0)
    
    def _detect_yes_no(self, current_time):
        """
        Detecta gestos de SÍ (asentir) o NO (negar) analizando el historial.
        
        SÍ = Movimiento vertical rápido (arriba-abajo-arriba)
        NO = Movimiento horizontal rápido (izq-der-izq)
        
        Returns:
            Gesture.YES, Gesture.NO, o Gesture.NONE
        """
        # Verificar cooldown
        if current_time - self.yes_no_cooldown < 1.0:  # 1 segundo entre gestos sí/no
            return Gesture.NONE
        
        if len(self.head_history) < 10:  # Necesitamos suficiente historial
            return Gesture.NONE
        
        # Analizar últimos frames
        recent = self.head_history[-15:]  # Últimos 15 frames (~0.5 segundos)
        
        x_vals = [h[1] for h in recent]
        y_vals = [h[2] for h in recent]
        
        # Calcular rangos de movimiento
        x_range = max(x_vals) - min(x_vals)
        y_range = max(y_vals) - min(y_vals)
        
        # Umbral mínimo de movimiento
        min_movement = 0.15
        
        # Detectar SÍ (asentir) - movimiento vertical predominante
        if y_range > min_movement and y_range > x_range * 1.5:
            # Verificar patrón: abajo -> arriba -> abajo (o viceversa)
            y_trend = [y_vals[i] - y_vals[i-1] for i in range(1, len(y_vals))]
            direction_changes = sum(1 for i in range(1, len(y_trend)) 
                                   if y_trend[i] * y_trend[i-1] < 0)
            
            if direction_changes >= 1:  # Al menos un cambio de dirección
                self.yes_no_cooldown = current_time
                print("✓ Gesto detectado: SÍ (asentir)")
                return Gesture.YES
        
        # Detectar NO (negar) - movimiento horizontal predominante
        if x_range > min_movement and x_range > y_range * 1.5:
            # Verificar patrón: izq -> der -> izq (o viceversa)
            x_trend = [x_vals[i] - x_vals[i-1] for i in range(1, len(x_vals))]
            direction_changes = sum(1 for i in range(1, len(x_trend)) 
                                   if x_trend[i] * x_trend[i-1] < 0)
            
            if direction_changes >= 1:  # Al menos un cambio de dirección
                self.yes_no_cooldown = current_time
                print("✗ Gesto detectado: NO (negar)")
                return Gesture.NO
        
        return Gesture.NONE
    
    def calibrate(self):
        """Reinicia la calibración de la posición de cabeza neutral."""
        self.nose_reference = None
        self.calibration_frames = 0
        self.head_history.clear()  # Limpiar historial también
        print("Calibración reiniciada. Mantené la cabeza en posición neutral...")
    
    def release(self):
        """Libera recursos."""
        if hasattr(self, 'face_landmarker'):
            self.face_landmarker.close()
