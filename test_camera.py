#!/usr/bin/env python3
"""
Script de prueba para verificar que la cámara y detección funcionan.
"""
import cv2
import sys
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from detector import GestureDetector

def main():
    print("=== Test de Cámara y Detección ===")
    print("Presioná 'q' para salir, 'c' para recalibrar")
    
    # Abrir cámara
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: No se pudo abrir la cámara!")
        print("Verificá que esté conectada y no esté siendo usada por otra app")
        return 1
    
    print("✓ Cámara abierta")
    
    # Inicializar detector
    detector = GestureDetector()
    print("✓ Detector inicializado")
    print("Mantené la cabeza neutral para calibrar...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error leyendo frame")
            break
        
        # Procesar
        frame, head_pose, gesture = detector.process_frame(frame)
        
        # Mostrar info en consola
        if gesture.value != "none":
            print(f"Gesto detectado: {gesture.value}")
        if head_pose.direction.value != "none":
            print(f"Cabeza: {head_pose.direction.value} (intensidad: {head_pose.intensity:.2f})")
        
        # Mostrar frame
        cv2.imshow("Test - Presiona 'q' para salir", frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            detector.calibrate()
    
    # Limpiar
    cap.release()
    detector.release()
    cv2.destroyAllWindows()
    print("Test finalizado")
    return 0

if __name__ == "__main__":
    sys.exit(main())
