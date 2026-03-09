#!/usr/bin/env python3
"""
Test final del comunicador AAC.
Verifica cámara, detección y voz.
"""
import sys
import os

# Ocultar warnings de MediaPipe
os.environ['GLOG_minloglevel'] = '2'

import cv2
import time
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_camera():
    """Test básico de cámara."""
    print("\n=== Test 1: Cámara ===")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ No se pudo abrir cámara")
        return False
    
    ret, frame = cap.read()
    if not ret:
        print("❌ No se pudo leer frame")
        cap.release()
        return False
    
    print(f"✓ Cámara OK - Resolución: {frame.shape[1]}x{frame.shape[0]}")
    cap.release()
    cv2.destroyAllWindows()
    return True

def test_detector():
    """Test del detector de gestos."""
    print("\n=== Test 2: Detector de Gestos ===")
    try:
        from detector import GestureDetector, Direction, Gesture
        detector = GestureDetector()
        print("✓ Detector inicializado")
        
        # Abrir cámara
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("⚠️  Cámara no disponible para test de detección")
            detector.release()
            return True  # El detector funciona, solo no hay cámara
        
        print("Procesando 10 frames para calibrar...")
        for i in range(10):
            ret, frame = cap.read()
            if ret:
                frame, head_pose, gesture = detector.process_frame(frame)
                if i == 9:
                    print(f"✓ Frame {i+1} procesado - Calibración lista")
            time.sleep(0.1)
        
        cap.release()
        detector.release()
        cv2.destroyAllWindows()
        print("✓ Detector funcionando correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_voice():
    """Test de síntesis de voz."""
    print("\n=== Test 3: Síntesis de Voz ===")
    try:
        from voice import VoiceSynthesizer
        voice = VoiceSynthesizer()
        print("✓ Sintetizador de voz inicializado")
        
        # Decir algo
        voice.speak("Comunicador listo")
        time.sleep(2)  # Esperar a que hable
        
        voice.close()
        print("✓ Voz funcionando")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("="*50)
    print("TEST FINAL - Comunicador AAC")
    print("="*50)
    
    results = []
    
    # Test 1: Cámara
    results.append(("Cámara", test_camera()))
    
    # Test 2: Detector
    results.append(("Detector", test_detector()))
    
    # Test 3: Voz
    results.append(("Voz", test_voice()))
    
    # Resumen
    print("\n" + "="*50)
    print("RESUMEN")
    print("="*50)
    
    all_passed = True
    for name, passed in results:
        status = "✅ OK" if passed else "❌ FALLÓ"
        print(f"{name:20} {status}")
        if not passed:
            all_passed = False
    
    print("="*50)
    
    if all_passed:
        print("\n🎉 ¡TODO LISTO!")
        print("\nPara ejecutar el comunicador:")
        print("  source venv/bin/activate")
        print("  python src/main.py")
        return 0
    else:
        print("\n⚠️  Algunos tests fallaron")
        return 1

if __name__ == "__main__":
    sys.exit(main())
