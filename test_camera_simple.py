#!/usr/bin/env python3
"""
Test simple de cámara usando solo Python estándar y /dev/video0 directamente.
No requiere OpenCV ni MediaPipe instalados.
"""
import os
import sys
import select
import fcntl
import mmap
import struct

# Constantes V4L2
VIDIOC_QUERYCAP = 0x80685600
VIDIOC_S_FMT = 0xc0d05605
VIDIOC_G_FMT = 0xc0d05604
VIDIOC_REQBUFS = 0xc0145608
VIDIOC_QUERYBUF = 0xc0445609
VIDIOC_QBUF = 0xc044560f
VIDIOC_DQBUF = 0xc0445611
VIDIOC_STREAMON = 0x40045612
VIDIOC_STREAMOFF = 0x40045613

V4L2_BUF_TYPE_VIDEO_CAPTURE = 1
V4L2_MEMORY_MMAP = 1
V4L2_PIX_FMT_MJPEG = 0x47504a4d
V4L2_FIELD_NONE = 1

def test_camera_access():
    """Prueba acceso básico a la cámara."""
    print("=== Test de Acceso a Cámara ===\n")
    
    device = "/dev/video0"
    
    # 1. Verificar que el dispositivo existe
    if not os.path.exists(device):
        print(f"❌ Error: {device} no existe")
        return False
    
    print(f"✓ Dispositivo {device} existe")
    
    # 2. Verificar permisos
    if not os.access(device, os.R_OK):
        print(f"⚠️  Advertencia: No tienes permisos de lectura en {device}")
        print("   Ejecuta: sudo usermod -aG video $USER")
        print("   (y cierra/reabre sesión)")
        # Intentar de todos modos con sudo si está disponible
    else:
        print(f"✓ Tienes permisos de lectura")
    
    # 3. Intentar abrir el dispositivo
    try:
        fd = os.open(device, os.O_RDWR)
        print(f"✓ Dispositivo abierto correctamente")
    except PermissionError:
        print(f"❌ Error de permisos al abrir {device}")
        print("   Solución: sudo chmod 666 /dev/video0 (temporal)")
        print("   O: sudo usermod -aG video $USER (permanente)")
        return False
    except Exception as e:
        print(f"❌ Error al abrir dispositivo: {e}")
        return False
    
    # 4. Cerrar
    os.close(fd)
    print(f"✓ Dispositivo cerrado correctamente\n")
    
    return True

def check_camera_capabilities():
    """Muestra información de la cámara."""
    print("=== Información de la Cámara ===\n")
    
    try:
        # Intentar leer información del dispositivo
        with open("/sys/class/video4linux/video0/name", "r") as f:
            name = f.read().strip()
            print(f"Nombre: {name}")
    except:
        print("Nombre: No disponible")
    
    try:
        import subprocess
        result = subprocess.run(["ls", "-la", "/dev/video0"], 
                              capture_output=True, text=True)
        print(f"Dispositivo: {result.stdout.strip()}")
    except:
        pass
    
    print()

def test_imports():
    """Verifica qué librerías de visión están disponibles."""
    print("=== Librerías Disponibles ===\n")
    
    libs = {
        "cv2 (OpenCV)": "opencv-python",
        "mediapipe": "mediapipe",
        "numpy": "numpy",
        "PyQt6": "PyQt6",
        "pyttsx3": "pyttsx3"
    }
    
    for lib, package in libs.items():
        try:
            __import__(lib.split()[0])
            print(f"✓ {lib}: Instalado")
        except ImportError:
            print(f"❌ {lib}: No instalado (pip install {package})")
    
    print()

def main():
    print("\n" + "="*50)
    print("TEST DE CÁMARA - Comunicador AAC")
    print("="*50 + "\n")
    
    # Mostrar info
    check_camera_capabilities()
    
    # Test acceso
    camera_ok = test_camera_access()
    
    # Test imports
    test_imports()
    
    # Resumen
    print("="*50)
    if camera_ok:
        print("✅ CÁMARA ACCESIBLE")
        print("="*50)
        print("\nPara ejecutar el test completo necesitas instalar:")
        print("  pip install opencv-python mediapipe")
        print("\nLuego ejecuta:")
        print("  python test_camera.py")
    else:
        print("⚠️  CÁMARA DETECTADA PERO NO ACCESIBLE")
        print("="*50)
        print("\nSoluciones:")
        print("1. Permisos temporales: sudo chmod 666 /dev/video0")
        print("2. Permisos permanentes: sudo usermod -aG video $USER")
        print("   (cerrar y reabrir sesión después)")
    print()
    
    return 0 if camera_ok else 1

if __name__ == "__main__":
    sys.exit(main())
