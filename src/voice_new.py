"""
Síntesis de voz mejorada para el comunicador AAC.
Usa gTTS (Google Text-to-Speech) por defecto - suena muy natural.
Fallback a pyttsx3 si no hay internet.
"""
import os
import sys
import threading
import queue
import time
import tempfile
from typing import Optional
from pathlib import Path

class VoiceSynthesizer:
    def __init__(self, language='es', slow=False):
        """
        Inicializa el sintetizador de voz mejorado.
        
        Args:
            language: Código de idioma (es, en, etc.)
            slow: Si True, habla más lento (útil para niños)
        """
        self.language = language
        self.slow = slow
        self.speech_queue = queue.Queue()
        self.speaking = False
        self.using_gtts = False
        self.temp_dir = tempfile.mkdtemp()
        
        # Intentar usar gTTS primero
        self._try_gtts()
        
        # Iniciar worker thread
        self._start_worker()
    
    def _try_gtts(self):
        """Intenta usar gTTS, si falla usa pyttsx3."""
        try:
            from gtts import gTTS
            import urllib.request
            
            # Test de conectividad
            urllib.request.urlopen('https://www.google.com', timeout=3)
            
            self.using_gtts = True
            self.gtts_class = gTTS
            print("✓ Voz: gTTS (Google) - Suena natural")
            
        except Exception as e:
            self.using_gtts = False
            self._init_pyttsx3()
            print(f"✓ Voz: pyttsx3 (offline) - Usando espeak")
    
    def _init_pyttsx3(self):
        """Inicializa pyttsx3 como fallback."""
        import pyttsx3
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 1.0)
        
        # Intentar obtener voz en español
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'spanish' in voice.name.lower() or 'español' in voice.name.lower() or 'es_' in voice.id:
                self.engine.setProperty('voice', voice.id)
                break
    
    def _start_worker(self):
        """Inicia el thread worker para procesar la cola de voz."""
        def worker():
            while True:
                text = self.speech_queue.get()
                if text is None:  # Señal de cierre
                    break
                self.speaking = True
                self._speak_impl(text)
                self.speaking = False
        
        self.worker_thread = threading.Thread(target=worker, daemon=True)
        self.worker_thread.start()
    
    def _speak_impl(self, text: str):
        """Implementación real del habla."""
        if self.using_gtts:
            self._speak_gtts(text)
        else:
            self._speak_pyttsx3(text)
    
    def _speak_gtts(self, text: str):
        """Usa gTTS para hablar."""
        try:
            import urllib.request
            urllib.request.urlopen('https://www.google.com', timeout=3)
            
            # Crear archivo temporal
            temp_file = os.path.join(self.temp_dir, f"speech_{time.time()}.mp3")
            
            # Generar audio
            tts = self.gtts_class(text=text, lang=self.language, slow=self.slow)
            tts.save(temp_file)
            
            # Reproducir con ffplay (mejor compatibilidad)
            os.system(f"ffplay -nodisp -autoexit -loglevel quiet '{temp_file}' 2>/dev/null")
            
            # Limpiar archivo
            try:
                os.remove(temp_file)
            except:
                pass
                
        except Exception as e:
            # Si falla gTTS, intentar pyttsx3
            print(f"gTTS falló ({e}), usando pyttsx3...")
            if not hasattr(self, 'engine'):
                self._init_pyttsx3()
            self._speak_pyttsx3(text)
    
    def _speak_pyttsx3(self, text: str):
        """Usa pyttsx3 para hablar."""
        self.engine.say(text)
        self.engine.runAndWait()
    
    def speak(self, text: str, priority: bool = False):
        """
        Añade texto a la cola de voz.
        
        Args:
            text: Texto a pronunciar
            priority: Si es True, interrumpe lo que se está diciendo
        """
        if priority:
            # Limpiar cola
            while not self.speech_queue.empty():
                try:
                    self.speech_queue.get_nowait()
                except queue.Empty:
                    break
            # Detener habla actual
            self.stop()
        
        self.speech_queue.put(text)
    
    def stop(self):
        """Detiene la voz actual."""
        if hasattr(self, 'engine'):
            self.engine.stop()
        # Limpiar cola
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
    
    def set_rate(self, rate: int):
        """Cambia la velocidad de habla (solo pyttsx3)."""
        if not self.using_gtts and hasattr(self, 'engine'):
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Cambia el volumen (0.0 a 1.0)."""
        if not self.using_gtts and hasattr(self, 'engine'):
            self.volume = max(0.0, min(1.0, volume))
            self.engine.setProperty('volume', self.volume)
    
    def is_speaking(self) -> bool:
        """Retorna True si está hablando."""
        return self.speaking or not self.speech_queue.empty()
    
    def test_voices(self):
        """Prueba la voz actual."""
        if self.using_gtts:
            print("\n=== Probando voz gTTS (Google) ===")
            self.speak("Hola, soy el comunicador AAC. Mi voz suena natural.")
        else:
            print("\n=== Probando voz pyttsx3 ===")
            self.speak("Hola, soy el comunicador AAC.")
    
    def close(self):
        """Libera recursos."""
        self.speech_queue.put(None)
        self.worker_thread.join(timeout=2)
        
        # Limpiar archivos temporales
        try:
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except:
            pass
