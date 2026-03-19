"""
Text-to-speech functionality using pyttsx3
"""
import pyttsx3
import threading
from typing import Optional
from backend.config.settings import settings
from backend.utils.logger import log


class TextToSpeech:
    """Text-to-speech service using pyttsx3"""

    def __init__(self):
        """Initialize text-to-speech engine"""
        try:
            self.engine = pyttsx3.init()
            self._speak_lock = threading.Lock()
            self._configure_engine()
            self.enabled = True
            log.info("Text-to-speech initialized successfully")

        except Exception as e:
            log.error(f"Failed to initialize TTS engine: {str(e)}")
            self.engine = None
            self.enabled = False

    def _configure_engine(self):
        """Configure TTS engine with default settings"""
        if not self.engine:
            return

        try:
            # Set properties
            self.engine.setProperty('rate', 175)  # Speed of speech
            self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)

            # Try to set a nice voice
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'f' in voice.id.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                else:
                    # Use first available voice
                    self.engine.setProperty('voice', voices[0].id)

            log.debug("TTS engine configured")

        except Exception as e:
            log.error(f"Error configuring TTS engine: {str(e)}")

    def _speak_blocking(self, text: str):
        """Speak text in a serialized, blocking manner."""
        with self._speak_lock:
            self.engine.stop()
            self.engine.say(text)
            self.engine.runAndWait()

    def speak(self, text: str, wait: bool = True):
        """
        Convert text to speech

        Args:
            text: Text to speak
            wait: Wait for speech to complete
        """
        if not self.enabled or not self.engine:
            log.warning("TTS not available")
            return

        try:
            log.info(f"Speaking: {text[:50]}...")

            if wait:
                self._speak_blocking(text)
            else:
                thread = threading.Thread(target=self._speak_blocking, args=(text,), daemon=True)
                thread.start()

        except Exception as e:
            log.error(f"Error in text-to-speech: {str(e)}")

    def speak_async(self, text: str):
        """
        Speak text asynchronously (non-blocking)

        Args:
            text: Text to speak
        """
        self.speak(text, wait=False)

    def stop(self):
        """Stop current speech"""
        if self.engine:
            try:
                self.engine.stop()
                log.debug("Speech stopped")
            except Exception as e:
                log.error(f"Error stopping speech: {str(e)}")

    def set_rate(self, rate: int):
        """
        Set speech rate

        Args:
            rate: Speech rate (words per minute, typically 100-200)
        """
        if self.engine:
            try:
                self.engine.setProperty('rate', rate)
                log.info(f"Speech rate set to: {rate}")
            except Exception as e:
                log.error(f"Error setting speech rate: {str(e)}")

    def set_volume(self, volume: float):
        """
        Set speech volume

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        if self.engine:
            try:
                volume = max(0.0, min(1.0, volume))  # Clamp to 0-1
                self.engine.setProperty('volume', volume)
                log.info(f"Speech volume set to: {volume}")
            except Exception as e:
                log.error(f"Error setting volume: {str(e)}")

    def set_voice(self, voice_id: Optional[str] = None, gender: Optional[str] = None):
        """
        Change voice

        Args:
            voice_id: Specific voice ID
            gender: Voice gender ('male' or 'female')
        """
        if not self.engine:
            return

        try:
            voices = self.engine.getProperty('voices')

            if voice_id:
                # Set specific voice by ID
                self.engine.setProperty('voice', voice_id)
                log.info(f"Voice set to: {voice_id}")

            elif gender and voices:
                # Find voice by gender
                for voice in voices:
                    if gender.lower() in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        log.info(f"Voice set to: {voice.name}")
                        break

        except Exception as e:
            log.error(f"Error setting voice: {str(e)}")

    def list_voices(self) -> list:
        """
        Get available voices

        Returns:
            List of available voice information
        """
        if not self.engine:
            return []

        try:
            voices = self.engine.getProperty('voices')
            voice_list = []

            for voice in voices:
                voice_list.append({
                    'id': voice.id,
                    'name': voice.name,
                    'languages': voice.languages,
                    'gender': voice.gender
                })

            return voice_list

        except Exception as e:
            log.error(f"Error listing voices: {str(e)}")
            return []

    def save_to_file(self, text: str, filename: str):
        """
        Save speech to audio file

        Args:
            text: Text to convert
            filename: Output filename
        """
        if not self.engine:
            log.warning("TTS not available")
            return

        try:
            self.engine.save_to_file(text, filename)
            self.engine.runAndWait()
            log.info(f"Speech saved to file: {filename}")

        except Exception as e:
            log.error(f"Error saving speech to file: {str(e)}")
