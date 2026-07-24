"""
Speech-to-text functionality using various engines
"""
import speech_recognition as sr
from typing import Optional
from backend.config.settings import settings
from backend.utils.logger import log


class SpeechToText:
    """Speech-to-text service using SpeechRecognition library"""

    def __init__(self):
        """Initialize speech recognition"""
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.engine = settings.speech_recognition_engine

        # Adjust recognition settings for better accuracy
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        self.recognizer.operation_timeout = 12

        log.info(f"Speech-to-text initialized with engine: {self.engine}")

    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """
        Listen for speech and convert to text

        Args:
            timeout: Maximum time to wait for speech to start
            phrase_time_limit: Maximum time for phrase

        Returns:
            Recognized text or None
        """
        try:
            if self.microphone is None:
                self.microphone = sr.Microphone()

            with self.microphone as source:
                log.info("Listening...")

                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Listen for audio
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                log.info("Processing speech...")

                # Recognize speech using configured engine
                text = self._recognize_audio(audio)

                if text:
                    log.info(f"Recognized: {text}")
                    return text
                else:
                    log.warning("No speech recognized")
                    return None

        except sr.WaitTimeoutError:
            log.warning("Listening timed out")
            return None
        except sr.UnknownValueError:
            log.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            log.error(f"Speech recognition service error: {e}")
            return None
        except Exception as e:
            log.error(f"Error in speech recognition: {str(e)}")
            return None

    def listen_for_wake_word(self, wake_word: str = None) -> bool:
        """
        Listen for wake word

        Args:
            wake_word: Wake word to listen for (default from settings)

        Returns:
            True if wake word detected
        """
        if wake_word is None:
            wake_word = settings.wake_word.lower()

        text = self.listen(timeout=30, phrase_time_limit=3)

        if text and wake_word in text.lower():
            log.info(f"Wake word '{wake_word}' detected")
            return True

        return False

    def _recognize_audio(self, audio) -> Optional[str]:
        """
        Recognize audio using configured engine

        Args:
            audio: Audio data

        Returns:
            Recognized text or None
        """
        try:
            if self.engine == "google":
                return self.recognizer.recognize_google(audio)
            elif self.engine == "sphinx":
                return self.recognizer.recognize_sphinx(audio)
            elif self.engine == "wit":
                return self.recognizer.recognize_wit(audio)
            else:
                # Default to Google
                return self.recognizer.recognize_google(audio)

        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            if self.engine == "google":
                try:
                    # Best-effort offline fallback when network speech API fails.
                    return self.recognizer.recognize_sphinx(audio)
                except Exception:
                    pass
            log.error(f"Recognition service error: {e}")
            return None

    def recognize_from_file(self, audio_file_path: str) -> Optional[str]:
        """
        Recognize speech from audio file

        Args:
            audio_file_path: Path to audio file

        Returns:
            Recognized text or None
        """
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
                text = self._recognize_audio(audio)

                if text:
                    log.info(f"Recognized from file: {text}")
                return text

        except Exception as e:
            log.error(f"Error recognizing from file: {str(e)}")
            return None

    def set_engine(self, engine: str):
        """
        Change speech recognition engine

        Args:
            engine: Engine name (google, sphinx, wit)
        """
        self.engine = engine
        log.info(f"Speech recognition engine changed to: {engine}")

    def calibrate_microphone(self, duration: float = 1.0):
        """
        Calibrate microphone for ambient noise

        Args:
            duration: Calibration duration in seconds
        """
        try:
            if self.microphone is None:
                self.microphone = sr.Microphone()

            with self.microphone as source:
                log.info(f"Calibrating microphone for {duration} seconds...")
                self.recognizer.adjust_for_ambient_noise(source, duration=duration)
                log.info("Microphone calibrated")

        except Exception as e:
            log.error(f"Error calibrating microphone: {str(e)}")
