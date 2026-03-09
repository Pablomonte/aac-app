#!/usr/bin/env python3
"""
Test básico de cámara usando solo OpenCV.
Más liviano que test_camera.py (no requiere MediaPipe).
Muestra el feed de video y permite verificar que la cámara funciona.
"""
import sys
import cv2

def test_camera():
    print("=== Test Básico de Cámara ===\n")
    
    # Intentar abrir cámara
    print("Abriendo cámara /dev/video0...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: No se pudo abrir la cámara")
        print("   Verifica que esté conectada y no esté en uso")
        return 1
    
    # Obtener propiedades
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"✓ Cámara abierta")
    print(f"  Resolución: {width}x{height}")
    print(f"  FPS: {fps}")
    print()
    print("Mostrando video...")
    print("Presiona 'q' para salir")
    print()
    
    # Mostrar frames
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error leyendo frame")
            break
        
        frame_count += 1
        
        # Agregar texto informativo
        cv2.putText(frame, f"Frame: {frame_count}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "Presiona 'q' para salir", (10, height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Mostrar
        cv2.imshow("Test de Cámara - AAC", frame)
        
        # Salir con 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Limpiar
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n✅ Test completado - {frame_count} frames capturados")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(test_camera())
    except KeyboardInterrupt:
        print("\n\nInterrumpido por usuario")
        cv2.destroyAllWindows()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
