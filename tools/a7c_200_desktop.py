"""Silent single-shot recorder for serialized ILCE-7C 2.00 desktop replay."""
from collections import deque
from dataclasses import dataclass
import hashlib
import struct


EXPOSURE_DESTINATION = 0x20002
EXPOSURE_SOURCE = "av-cam/exposure-submit"
START = 0x1001
END = 0x1002


def sample_identity(sample, expected_sha256):
    digest = hashlib.sha256(sample).hexdigest()
    if not sample or len(sample) % 32 or digest != expected_sha256:
        raise ValueError("sample length or SHA-256 differs from the prepared input")
    return digest, len(sample)


@dataclass(frozen=True)
class PlayRequest:
    attempt: int
    capture_id: int
    index: int
    sample_sha256: str
    sample_bytes: int


class SingleShotRecorder:
    """The caller supplies attempt boundaries and serializes lifecycle and delivery."""

    def __init__(self, capacity=4):
        if capacity < 1:
            raise ValueError("queue capacity must be positive")
        self._capacity = capacity
        self._queue = deque()
        self._sample = None
        self._last_attempt = 0
        self._active = None
        self._started = None
        self.dropped_full = 0

    def enable(self, sample: bytes, expected_sha256: str):
        identity = sample_identity(sample, expected_sha256)
        if self._sample is not None and identity != self._sample:
            raise ValueError("disable before changing the sample")
        self._sample = identity

    def disable(self):
        self._active = None
        self._started = None
        self._queue.clear()
        self._sample = None

    def begin_attempt(self):
        if self._sample is None:
            raise RuntimeError("recorder is disabled")
        self._last_attempt += 1
        self._active = self._last_attempt
        self._started = None
        return self._active

    def cancel(self, attempt):
        if attempt == self._active:
            self._active = None
            self._started = None

    def observe(self, attempt: int, source: str, destination: int, packet: bytes) -> bool:
        """Return whether a request was queued; no playback or sample IO on this path."""
        if self._active is None or attempt != self._active:
            return False
        if (source, destination) != (EXPOSURE_SOURCE, EXPOSURE_DESTINATION):
            return False
        if len(packet) not in (28, 40) or packet[0] != 4:
            return False
        kind = struct.unpack_from("<H", packet, 2)[0]
        if (kind, len(packet)) not in ((START, 28), (END, 40)):
            return False
        marker, capture_id, index = struct.unpack_from("<III", packet, 8)
        if marker != 0xf000:
            return False
        key = (capture_id, index)
        if kind == START:
            if self._started is not None and self._started != key:
                self.cancel(attempt)
            else:
                self._started = key
            return False

        matches = self._started == key
        self.cancel(attempt)  # A conflicting, orphan or duplicate end cannot reopen a shot.
        if not matches:
            return False
        if len(self._queue) == self._capacity:
            self.dropped_full += 1
            return False
        self._queue.append(PlayRequest(attempt, capture_id, index, *self._sample))
        return True

    def take_request(self):
        """Pop one request for the recorder or an offline player, outside observe()."""
        return self._queue.popleft() if self._queue else None
