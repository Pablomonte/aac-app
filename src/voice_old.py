"""
Síntesis de voz para el comunicador AAC.
Usa pyttsx3 para funcionar offline.
"""
import pyttsx3
import threading
import queue
from typing import Optional

class VoiceSynthesizer:
    def __init__(self, language='spanish', rate=150, volume=1.0):
        """
        Inicializa el sintetizador de voz.
        
        Args:
            language: Idioma (spanish, english)
            rate: Velocidad de habla (palabras por minuto)
            volume: Volumen (0.0 a 1.0)
        """
        self.engine = pyttsx3.init()
        self.rate = rate
        self.volume = volume
        self.language = language
        
        # Configurar propiedades
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)
        
        # Intentar obtener voz en español
        voices = self.engine.getProperty('voices')
        spanish_voice = None
        
        for voice in voices:
            if 'spanish' in voice.name.lower() or 'español' in voice.name.lower() or 'es_' in voice.id:
                spanish_voice = voice
                break
        
        if spanish_voice:
            self.engine.setProperty('voice', spanish_voice.id)
            print(f"Voz seleccionada: {spanish_voice.name}")
        else:
            print("No se encontró voz en español, usando voz por defecto")
            print(f"Voces disponibles: {[v.name for v in voices]}")
        
        # Cola para hablar sin bloquear la interfaz
        self.speech_queue = queue.Queue()
        self.speaking = False
        self._start_worker()
    
    def _start_worker(self):
        """Inicia el thread worker para procesar la cola de voz."""
        def worker():
            while True:
                text = self.speech_queue.get()
                if text is None:  # Señal de cierre
                    break
                self.speaking = True
                self.engine.say(text)
                self.engine.runAndWait()
                self.speaking = False
        
        self.worker_thread = threading.Thread(target=worker, daemon=True)
        self.worker_thread.start()
    
    def speak(self, text: str, priority: bool = False):
        """
        Añade texto a la cola de voz.
        
        Args:
            text: Texto a pronunciar
            priority: Si es True, interrumpe lo que se está diciendo
        """
        if priority:
            # Limpiar cola y detener habla actual
            while not self.speech_queue.empty():
                try:
                    self.speech_queue.get_nowait()
                except queue.Empty:
                    break
        
        self.speech_queue.put(text)
    
    def stop(self):
        """Detiene la voz actual."""
        self.engine.stop()
        # Limpiar cola
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
    
    def set_rate(self, rate: int):
        """Cambia la velocidad de habla."""
        self.rate = rate
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Cambia el volumen (0.0 a 1.0)."""
        self.volume = max(0.0, min(1.0, volume))
        self.engine.setProperty('volume', self.volume)
    
    def is_speaking(self) -> bool:
        """Retorna True si está hablando."""
        return self.speaking or not self.speech_queue.empty()
    
    def test_voices(self):
        """Prueba todas las voces disponibles."""
        voices = self.engine.getProperty('voices')
        print("\n=== Voces disponibles ===")
        for i, voice in enumerate(voices):
            print(f"{i}: {voice.name} - {voice.id}")
            self.engine.setProperty('voice', voice.id)
            self.engine.say(f"Voz número {i}")
            self.engine.runAndWait()
    
    def close(self):
        """Libera recursos."""
        self.speech_queue.put(None)
        self.worker_thread.join(timeout=1)
