import logging
from pathlib import Path

import pygame


class SoundController:
    """Centralized sound management for the game (pygame.mixer)."""

    def __init__(self, base_dir: str | None = None, num_channels: int = 8) -> None:
        self._logger = logging.getLogger(__name__)
        self._base_dir = Path(base_dir) if base_dir else Path(__file__).resolve().parent.parent
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._volumes: dict[str, float] = {}
        self._muted = False
        self._master_volume = 1.0
        self._initialized = False
        self._init_mixer(num_channels)

    def _init_mixer(self, num_channels: int) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(num_channels)
            self._initialized = True
        except Exception:
            self._logger.exception("Failed to initialize pygame mixer.")
            self._initialized = False

    def load_sound(self, name: str, path: str, volume: float = 1.0) -> bool:
        """Load and cache a sound. Returns True on success."""
        if not self._initialized:
            self._logger.warning("Mixer not initialized; cannot load sound '%s'.", name)
            return False
        if name in self._sounds:
            return True

        file_path = Path(path)
        if not file_path.is_absolute():
            file_path = self._base_dir / file_path

        if not file_path.exists():
            self._logger.warning("Sound file not found: %s", file_path)
            return False

        try:
            sound = pygame.mixer.Sound(str(file_path))
            self._sounds[name] = sound
            self._volumes[name] = self._clamp_volume(volume)
            self._apply_volume(name)
            return True
        except Exception:
            self._logger.exception("Failed to load sound '%s' from %s.", name, file_path)
            return False

    def play(self, name: str, loops: int = 0) -> None:
        """Play a cached sound by name. Missing/muted sounds are skipped safely."""
        if not self._initialized or self._muted:
            return
        sound = self._sounds.get(name)
        if sound is None:
            self._logger.debug("Sound '%s' is not loaded; skipping play.", name)
            return
        try:
            sound.play(loops=loops)
        except Exception:
            self._logger.exception("Failed to play sound '%s'.", name)

    def stop(self, name: str | None = None) -> None:
        """Stop one sound or all sounds."""
        if not self._initialized:
            return
        try:
            if name is None:
                pygame.mixer.stop()
                return
            sound = self._sounds.get(name)
            if sound is not None:
                sound.stop()
        except Exception:
            self._logger.exception("Failed to stop sound '%s'.", name)

    def pause(self) -> None:
        if self._initialized:
            pygame.mixer.pause()

    def unpause(self) -> None:
        if self._initialized:
            pygame.mixer.unpause()

    def set_volume(self, name: str, volume: float) -> None:
        if name not in self._sounds:
            self._logger.debug("Cannot set volume for unknown sound '%s'.", name)
            return
        self._volumes[name] = self._clamp_volume(volume)
        self._apply_volume(name)

    def set_master_volume(self, volume: float) -> None:
        self._master_volume = self._clamp_volume(volume)
        for name in self._sounds:
            self._apply_volume(name)

    def mute(self) -> None:
        self._muted = True

    def unmute(self) -> None:
        self._muted = False

    def toggle_mute(self) -> bool:
        self._muted = not self._muted
        return self._muted

    @property
    def is_muted(self) -> bool:
        return self._muted

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    def _apply_volume(self, name: str) -> None:
        sound = self._sounds.get(name)
        if sound is None:
            return
        volume = self._volumes.get(name, 1.0) * self._master_volume
        sound.set_volume(self._clamp_volume(volume))

    @staticmethod
    def _clamp_volume(volume: float) -> float:
        return max(0.0, min(float(volume), 1.0))
