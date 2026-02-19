"""
Speaker recognition using voice embeddings
"""
import pickle
import numpy as np
from pathlib import Path
from typing import Optional, Dict
from backend.config.settings import settings, enable_speaker_recognition_bool
from backend.utils.logger import log

try:
    from resemblyzer import VoiceEncoder, preprocess_wav
    import sounddevice as sd
    import scipy.io.wavfile as wavfile
    SPEAKER_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEAKER_RECOGNITION_AVAILABLE = False
    log.warning("Speaker recognition libraries not available")


class SpeakerRecognition:
    """Speaker recognition service using voice embeddings"""

    def __init__(self):
        """Initialize speaker recognition"""
        self.enabled = enable_speaker_recognition_bool and SPEAKER_RECOGNITION_AVAILABLE
        self.model_path = Path(settings.speaker_model_path)
        self.model_path.mkdir(parents=True, exist_ok=True)

        self.encoder = None
        self.speaker_embeddings = {}

        if self.enabled:
            try:
                self.encoder = VoiceEncoder()
                self._load_speaker_embeddings()
                log.info("Speaker recognition initialized")
            except Exception as e:
                log.error(f"Failed to initialize speaker recognition: {str(e)}")
                self.enabled = False
        else:
            log.info("Speaker recognition disabled or not available")

    def _load_speaker_embeddings(self):
        """Load saved speaker embeddings from disk"""
        embeddings_file = self.model_path / "speaker_embeddings.pkl"

        if embeddings_file.exists():
            try:
                with open(embeddings_file, 'rb') as f:
                    self.speaker_embeddings = pickle.load(f)
                log.info(f"Loaded {len(self.speaker_embeddings)} speaker profiles")
            except Exception as e:
                log.error(f"Error loading speaker embeddings: {str(e)}")
                self.speaker_embeddings = {}

    def _save_speaker_embeddings(self):
        """Save speaker embeddings to disk"""
        embeddings_file = self.model_path / "speaker_embeddings.pkl"

        try:
            with open(embeddings_file, 'wb') as f:
                pickle.dump(self.speaker_embeddings, f)
            log.info("Speaker embeddings saved")
        except Exception as e:
            log.error(f"Error saving speaker embeddings: {str(e)}")

    def enroll_speaker(self, speaker_name: str, audio_path: str = None, duration: int = 5) -> bool:
        """
        Enroll a new speaker by recording their voice

        Args:
            speaker_name: Name to identify the speaker
            audio_path: Optional path to audio file, if None will record
            duration: Recording duration in seconds (if recording)

        Returns:
            True if enrollment successful
        """
        if not self.enabled:
            log.warning("Speaker recognition not available")
            return False

        try:
            if audio_path:
                # Load from file
                wav = preprocess_wav(audio_path)
            else:
                # Record audio
                log.info(f"Recording {duration} seconds for speaker enrollment...")
                wav = self._record_audio(duration)

            # Generate embedding
            embedding = self.encoder.embed_utterance(wav)

            # Store embedding
            self.speaker_embeddings[speaker_name] = embedding
            self._save_speaker_embeddings()

            log.info(f"Speaker '{speaker_name}' enrolled successfully")
            return True

        except Exception as e:
            log.error(f"Error enrolling speaker: {str(e)}")
            return False

    def identify_speaker(self, audio_path: str = None, duration: int = 3, threshold: float = 0.75) -> Optional[str]:
        """
        Identify speaker from audio

        Args:
            audio_path: Optional path to audio file, if None will record
            duration: Recording duration in seconds (if recording)
            threshold: Similarity threshold (0-1)

        Returns:
            Speaker name or None if not recognized
        """
        if not self.enabled:
            return None

        if not self.speaker_embeddings:
            log.warning("No enrolled speakers")
            return None

        try:
            if audio_path:
                # Load from file
                wav = preprocess_wav(audio_path)
            else:
                # Record audio
                log.info(f"Recording {duration} seconds for speaker identification...")
                wav = self._record_audio(duration)

            # Generate embedding
            embedding = self.encoder.embed_utterance(wav)

            # Compare with stored embeddings
            best_match = None
            best_similarity = 0.0

            for speaker_name, speaker_embedding in self.speaker_embeddings.items():
                similarity = self._compute_similarity(embedding, speaker_embedding)

                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = speaker_name

            if best_similarity >= threshold:
                log.info(f"Identified speaker: {best_match} (similarity: {best_similarity:.2f})")
                return best_match
            else:
                log.info(f"Speaker not recognized (best similarity: {best_similarity:.2f})")
                return None

        except Exception as e:
            log.error(f"Error identifying speaker: {str(e)}")
            return None

    def _record_audio(self, duration: int, sample_rate: int = 16000) -> np.ndarray:
        """
        Record audio from microphone

        Args:
            duration: Recording duration in seconds
            sample_rate: Sample rate in Hz

        Returns:
            Audio waveform as numpy array
        """
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype='float32'
        )
        sd.wait()

        # Flatten and normalize
        wav = recording.flatten()
        return wav

    def _compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between embeddings

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            Similarity score (0-1)
        """
        # Cosine similarity
        similarity = np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
        )

        # Convert to 0-1 range
        similarity = (similarity + 1) / 2

        return float(similarity)

    def remove_speaker(self, speaker_name: str) -> bool:
        """
        Remove an enrolled speaker

        Args:
            speaker_name: Speaker name to remove

        Returns:
            True if removed successfully
        """
        if speaker_name in self.speaker_embeddings:
            del self.speaker_embeddings[speaker_name]
            self._save_speaker_embeddings()
            log.info(f"Speaker '{speaker_name}' removed")
            return True

        log.warning(f"Speaker '{speaker_name}' not found")
        return False

    def list_speakers(self) -> list:
        """
        Get list of enrolled speakers

        Returns:
            List of speaker names
        """
        return list(self.speaker_embeddings.keys())

    def update_speaker(self, speaker_name: str, audio_path: str = None, duration: int = 5) -> bool:
        """
        Update speaker embedding with new audio

        Args:
            speaker_name: Speaker name to update
            audio_path: Optional path to audio file
            duration: Recording duration in seconds (if recording)

        Returns:
            True if updated successfully
        """
        if speaker_name not in self.speaker_embeddings:
            log.warning(f"Speaker '{speaker_name}' not found")
            return False

        return self.enroll_speaker(speaker_name, audio_path, duration)
