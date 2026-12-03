"""Full-press feedback for a serialized desktop callback stream. No device I/O."""
from collections import deque
from dataclasses import dataclass
import struct

from a7c_200_desktop import sample_identity


S2 = 0x15010030


@dataclass(frozen=True)
class PressRequest:
    number: int
    sample_sha256: str
    sample_bytes: int


class FullPressRecorder:
    """One instance per subscription. Only a release can rearm an already-held press."""

    def __init__(self, handle, capacity=4):
        if capacity < 1:
            raise ValueError("queue capacity must be positive")
        self.handle = handle
        self._capacity = capacity
        self._queue = deque()
        self._sample = None
        self._held = True
        self._number = 0
        self.dropped_full = 0

    def enable(self, sample, expected_sha256, *, initially_down):
        identity = sample_identity(sample, expected_sha256)
        if self._sample is not None:
            if self._sample != identity:
                raise ValueError("disable before changing the sample")
            return
        self._sample = identity
        # A genuinely unknown level is armed by the next release; enabling never emits sound.
        self._held = initially_down is not False

    def disable(self):
        self._sample = None
        self._queue.clear()
        self._held = True

    def observe(self, handle, event):
        if self._sample is None or handle != self.handle or len(event) != 24:
            return False
        code, _, down = struct.unpack_from("<3I", event)
        if code != S2 or down not in (0, 1) or self._held == down:
            return False
        self._held = bool(down)
        if not down:
            return False
        self._number += 1
        if len(self._queue) >= self._capacity:
            self.dropped_full += 1
            return False
        self._queue.append(PressRequest(self._number, *self._sample))
        return True

    def take_request(self):
        return self._queue.popleft() if self._queue else None
