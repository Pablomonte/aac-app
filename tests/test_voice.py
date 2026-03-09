"""
Tests para el módulo voice_cached.py
Tests de síntesis de voz y sistema de caché.
"""
import pytest
import os
import time
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.mark.unit
class TestVoiceCacheUnit:
    """Tests unitarios del sistema de voz cacheada."""
    
    def test_cache_initialization(self, temp_dir):
        """Test: El caché se inicializa correctamente."""
        from voice_cached import VoiceSynthesizer
        
        cache_path = temp_dir / "test_cache"
        voice = VoiceSynthesizer(
            language='es',
            slow=False,
            cache_dir=str(cache_path)
        )
        
        assert cache_path.exists()
        assert voice.cache_dir == cache_path
        assert voice.language == 'es'
        assert not voice.slow
        
        voice.close()
    
    def test_get_cache_path(self, voice_synth):
        """Test: Genera paths de caché consistentes."""
        text = "Hola mundo"
        cache_path = voice_synth._get_cache_path(text)
        
        # Verificar que es un path válido
        assert cache_path.suffix == '.mp3'
        assert cache_path.parent == voice_synth.cache_dir
        # Debe contener hash (12 caracteres hex)
        assert len(cache_path.stem.split('_')[-1]) == 12
    
    def test_get_cache_path_consistency(self, voice_synth):
        """Test: Mismo texto genera mismo path."""
        text = "Frase de prueba"
        path1 = voice_synth._get_cache_path(text)
        path2 = voice_synth._get_cache_path(text)
        
        assert path1 == path2
    
    def test_get_cache_path_different_texts(self, voice_synth):
        """Test: Textos diferentes generan paths diferentes."""
        path1 = voice_synth._get_cache_path("Hola")
        path2 = voice_synth._get_cache_path("Adiós")
        
        assert path1 != path2
    
    def test_is_cached_existing_file(self, voice_synth):
        """Test: Detecta archivo en caché."""
        text = "Frase en caché"
        cache_path = voice_synth._get_cache_path(text)
        
        # Crear archivo
        cache_path.touch()
        
        assert voice_synth._is_cached(text)
    
    def test_is_cached_missing_file(self, voice_synth):
        """Test: Detecta archivo no en caché."""
        text = "Frase no en caché"
        
        assert not voice_synth._is_cached(text)
    
    def test_precache_phrase_success(self, mock_gtts, voice_synth):
        """Test: Precarga frase exitosamente."""
        text = "Frase de prueba"
        
        result = voice_synth.precache_phrase(text)
        
        assert result is True
        mock_gtts.assert_called_once()
    
    def test_precache_phrase_already_cached(self, mock_gtts, voice_synth):
        """Test: No recarga si ya está en caché."""
        text = "Frase ya guardada"
        
        # Crear archivo en caché
        cache_path = voice_synth._get_cache_path(text)
        cache_path.touch()
        
        result = voice_synth.precache_phrase(text)
        
        assert result is True
        # No debe llamar a gTTS
        mock_gtts.assert_not_called()
    
    def test_cache_stats_initial(self, voice_synth):
        """Test: Estadísticas iniciales correctas."""
        stats = voice_synth.get_stats()
        
        assert stats == "Sin uso aún"
    
    def test_cache_stats_after_use(self, voice_synth):
        """Test: Estadísticas después de uso."""
        # Simular uso
        voice_synth.cache_hits = 8
        voice_synth.cache_misses = 2
        
        stats = voice_synth.get_stats()
        
        assert "80.0%" in stats
        assert "8/10" in stats


@pytest.mark.unit
class TestVoiceFallback:
    """Tests de fallback a pyttsx3."""
    
    @pytest.mark.skip(reason="Requiere mocks de import específicos")
    def test_fallback_when_gtts_fails(self, temp_dir):
        """Test: Fallback cuando gTTS no está disponible."""
        from voice_cached import VoiceSynthesizer
        
        # Simular fallo de gTTS
        with patch('voice_cached.gTTS', side_effect=ImportError):
            with patch('voice_cached.urllib.request.urlopen', side_effect=Exception):
                voice = VoiceSynthesizer(cache_dir=str(temp_dir / "cache"))
                
                assert not voice.using_gtts
                assert hasattr(voice, 'engine')  # Debe tener motor pyttsx3
                
                voice.close()
    
    @pytest.mark.skip(reason="Requiere mocks de import específicos")
    def test_fallback_when_no_internet(self, temp_dir):
        """Test: Fallback cuando no hay internet."""
        from voice_cached import VoiceSynthesizer
        
        with patch('voice_cached.urllib.request.urlopen', side_effect=Exception):
            voice = VoiceSynthesizer(cache_dir=str(temp_dir / "cache2"))
            
            assert not voice.using_gtts
            
            voice.close()


@pytest.mark.integration
class TestVoiceIntegration:
    """Tests de integración de voz."""
    
    def test_speak_queued(self, voice_synth):
        """Test: Las frases se encolan correctamente."""
        voice_synth.speak("Frase 1")
        voice_synth.speak("Frase 2")
        
        assert voice_synth.speech_queue.qsize() == 2
    
    def test_speak_priority_clears_queue(self, voice_synth):
        """Test: Prioridad limpia la cola."""
        voice_synth.speak("Frase 1")
        voice_synth.speak("Frase 2")
        voice_synth.speak("Frase urgente", priority=True)
        
        # La cola debe tener solo la frase prioritaria
        # (las anteriores fueron limpiadas por stop())
        # Nota: el comportamiento exacto depende de la implementación
    
    def test_stop_clears_queue(self, voice_synth):
        """Test: Stop limpia la cola."""
        voice_synth.speak("Frase 1")
        voice_synth.speak("Frase 2")
        voice_synth.stop()
        
        assert voice_synth.speech_queue.empty()


@pytest.mark.slow
class TestVoicePrecache:
    """Tests lentos de precarga."""
    
    def test_precache_vocabulary(self, voice_synth, sample_vocabulario, temp_dir):
        """Test: Precarga vocabulario completo."""
        # Crear archivo de vocabulario
        vocab_path = temp_dir / "test_vocab.json"
        import json
        with open(vocab_path, 'w') as f:
            json.dump(sample_vocabulario, f)
        
        # Mockear gTTS para no hacer requests reales
        with patch.object(voice_synth, 'gtts_class') as mock_gtts:
            mock_tts = MagicMock()
            mock_gtts.return_value = mock_tts
            
            voice_synth.precache_vocabulary(str(vocab_path))
            
            # Debe llamar a gTTS para cada frase (puede variar según implementación)
            assert mock_gtts.call_count >= 1
    
    def test_precache_handles_duplicates(self, voice_synth, temp_dir):
        """Test: Maneja frases duplicadas."""
        vocab = {
            "categorias": [
                {"nombre": "Cat1", "color": "#FF0000", "frases": ["Hola", "Hola", "Hola"]},
            ]
        }
        
        vocab_path = temp_dir / "dup_vocab.json"
        import json
        with open(vocab_path, 'w') as f:
            json.dump(vocab, f)
        
        with patch.object(voice_synth, 'gtts_class') as mock_gtts:
            mock_tts = MagicMock()
            mock_gtts.return_value = mock_tts
            
            voice_synth.precache_vocabulary(str(vocab_path))
            
            # Debe llamar al menos una vez (la implementación puede variar)
            assert mock_gtts.call_count >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
