#!/usr/bin/env python3
"""
Precarga todas las frases del vocabulario para funcionar offline.
Ejecutar: python precache_voices.py
"""
import sys
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from voice_cached import VoiceSynthesizer

def main():
    print("="*70)
    print("🎙️  PRECARGA DE VOCES - Comunicador AAC")
    print("="*70)
    print("\nEste script descarga todas las frases del vocabulario")
    print("para que funcionen offline sin delay.\n")
    
    vocab_path = Path(__file__).parent / "assets" / "vocabulario.json"
    
    if not vocab_path.exists():
        print(f"❌ Error: No se encontró {vocab_path}")
        return 1
    
    print(f"📄 Vocabulario: {vocab_path}")
    print()
    
    # Crear sintetizador
    voice = VoiceSynthesizer(language='es', slow=False)
    
    if not voice.using_gtts:
        print("⚠️  gTTS no disponible. No se puede precargar.")
        print("    Verifica tu conexión a internet.")
        return 1
    
    # Precargar todo
    voice.precache_vocabulary(str(vocab_path))
    
    print("\n" + "="*70)
    print("✅ ¡PRECARGA COMPLETADA!")
    print("="*70)
    print(f"\n📁 Ubicación del caché: {voice.cache_dir}")
    print("\nAhora las frases funcionan:")
    print("  ✓ Sin necesidad de internet")
    print("  ✓ Sin delay (instantáneas)")
    print("  ✓ Más suaves y naturales")
    print("\nPara usar el comunicador:")
    print("  python src/main.py")
    print("="*70)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
