"""
Síntesis de voz con caché para el comunicador AAC.
Precarga las frases del vocabulario para funcionar offline y sin delay.
"""
import os
import sys
import threading
import queue
import time
import hashlib
from pathlib import Path
from typing import Optional

class VoiceSynthesizer:
    """Voz con caché local - frases precargadas funcionan offline."""
    
    def __init__(self, language='es', slow=False, cache_dir='cache/voice'):
        self.language = language
        self.slow = slow
        self.speech_queue = queue.Queue()
        self.speaking = False
        self.using_gtts = False
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Estadísticas
        self.cache_hits = 0
        self.cache_misses = 0
        
        # Intentar usar gTTS
        self._try_gtts()
        
        # Iniciar worker
        self._start_worker()
        
        print(f"📁 Caché de voz: {self.cache_dir}")
    
    def _try_gtts(self):
        """Intenta usar gTTS, si falla usa pyttsx3."""
        try:
            from gtts import gTTS
            import urllib.request
            urllib.request.urlopen('https://www.google.com', timeout=3)
            self.using_gtts = True
            self.gtts_class = gTTS
            print("✓ Voz: gTTS (Google) con caché local")
        except Exception as e:
            self.using_gtts = False
            self._init_pyttsx3()
            print(f"⚠ gTTS no disponible, usando pyttsx3: {e}")
    
    def _init_pyttsx3(self):
        """Inicializa pyttsx3 como fallback."""
        import pyttsx3
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 1.0)
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'spanish' in voice.name.lower() or 'español' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
    
    def _get_cache_path(self, text):
        """Genera ruta de caché basada en el texto."""
        # Hash del texto para nombre de archivo único
        text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()[:12]
        safe_name = "".join(c if c.isalnum() else "_" for c in text[:30])
        return self.cache_dir / f"{safe_name}_{text_hash}.mp3"
    
    def _is_cached(self, text):
        """Verifica si el audio está en caché."""
        return self._get_cache_path(text).exists()
    
    def precache_phrase(self, text):
        """
        Precarga una frase en el caché.
        
        Args:
            text: Texto a precargar
            
        Returns:
            bool: True si se precargó exitosamente
        """
        if not self.using_gtts:
            return False
        
        cache_path = self._get_cache_path(text)
        if cache_path.exists():
            return True  # Ya está en caché
        
        try:
            tts = self.gtts_class(text=text, lang=self.language, slow=self.slow)
            tts.save(str(cache_path))
            return True
        except Exception as e:
            print(f"⚠ Error precargando '{text}': {e}")
            return False
    
    def precache_vocabulary(self, vocab_path):
        """
        Precarga todo el vocabulario desde el archivo JSON.
        
        Args:
            vocab_path: Ruta al archivo vocabulario.json
        """
        if not self.using_gtts:
            print("⚠ No se puede precargar sin gTTS")
            return
        
        import json
        
        try:
            with open(vocab_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            all_phrases = []
            for cat in data.get('categorias', []):
                all_phrases.extend(cat.get('frases', []))
            
            # Eliminar duplicados
            all_phrases = list(set(all_phrases))
            
            print(f"\n📥 Precargando {len(all_phrases)} frases...")
            print("(Esto puede tomar unos minutos la primera vez)\n")
            
            cached = 0
            errors = 0
            
            for i, phrase in enumerate(all_phrases, 1):
                if self._is_cached(phrase):
                    cached += 1
                    print(f"  [{i}/{len(all_phrases)}] ✓ {phrase[:40]}... (ya en caché)")
                else:
                    if self.precache_phrase(phrase):
                        cached += 1
                        print(f"  [{i}/{len(all_phrases)}] ✓ {phrase[:40]}... (descargado)")
                    else:
                        errors += 1
                        print(f"  [{i}/{len(all_phrases)}] ✗ {phrase[:40]}... (error)")
                
                # Pequeña pausa para no sobrecargar la API
                time.sleep(0.3)
            
            print(f"\n✅ Precarga completada: {cached} frases en caché")
            if errors > 0:
                print(f"⚠ {errors} frases con error")
            
            # También precargar "Sí" y "No" para feedback
            self.precache_phrase("Sí")
            self.precache_phrase("No")
            
        except Exception as e:
            print(f"⚠ Error leyendo vocabulario: {e}")
    
    def _start_worker(self):
        """Inicia el thread worker."""
        def worker():
            while True:
                text = self.speech_queue.get()
                if text is None:
                    break
                self.speaking = True
                self._speak_impl(text)
                self.speaking = False
        
        self.worker_thread = threading.Thread(target=worker, daemon=True)
        self.worker_thread.start()
    
    def _speak_impl(self, text: str):
        """Implementación del habla con caché."""
        if self.using_gtts:
            self._speak_cached(text)
        else:
            self._speak_pyttsx3(text)
    
    def _speak_cached(self, text: str):
        """Reproduce desde caché o genera y guarda."""
        cache_path = self._get_cache_path(text)
        
        if cache_path.exists():
            # Usar caché
            self.cache_hits += 1
            self._play_audio(str(cache_path))
        else:
            # Generar y guardar en caché
            self.cache_misses += 1
            try:
                tts = self.gtts_class(text=text, lang=self.language, slow=self.slow)
                tts.save(str(cache_path))
                self._play_audio(str(cache_path))
            except Exception as e:
                print(f"⚠ Error con gTTS: {e}")
                # Fallback a pyttsx3
                self._speak_pyttsx3(text)
    
    def _play_audio(self, audio_path: str):
        """Reproduce archivo de audio."""
        if sys.platform == 'linux':
            # Intentar varios reproductores
            os.system(f"ffplay -nodisp -autoexit -loglevel quiet '{audio_path}' 2>/dev/null || "
                     f"mpg123 -q '{audio_path}' 2>/dev/null || "
                     f"cvlc --play-and-exit --quiet '{audio_path}' 2>/dev/null")
    
    def _speak_pyttsx3(self, text: str):
        """Fallback con pyttsx3."""
        self.engine.say(text)
        self.engine.runAndWait()
    
    def speak(self, text: str, priority: bool = False):
        """Añade texto a la cola."""
        if priority:
            self.stop()
        self.speech_queue.put(text)
    
    def stop(self):
        """Detiene la voz."""
        if hasattr(self, 'engine'):
            self.engine.stop()
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
    
    def get_stats(self):
        """Devuelve estadísticas de uso del caché."""
        total = self.cache_hits + self.cache_misses
        if total == 0:
            return "Sin uso aún"
        hit_rate = (self.cache_hits / total) * 100
        return f"Caché: {hit_rate:.1f}% hits ({self.cache_hits}/{total})"
    
    def close(self):
        """Limpia recursos."""
        self.speech_queue.put(None)
        self.worker_thread.join(timeout=2)


def precache_all():
    """Precarga todo el vocabulario desde línea de comandos."""
    print("="*60)
    print("🎙️  PRECARGA DE VOCES - Comunicador AAC")
    print("="*60)
    
    vocab_path = Path(__file__).parent.parent / "assets" / "vocabulario.json"
    
    if not vocab_path.exists():
        print(f"❌ No se encontró: {vocab_path}")
        return
    
    voice = VoiceSynthesizer()
    voice.precache_vocabulary(str(vocab_path))
    
    print("\n✅ Listo! Las frases ahora funcionan offline.")
    print(f"📁 Ubicación: {voice.cache_dir}")


if __name__ == "__main__":
    precache_all()
