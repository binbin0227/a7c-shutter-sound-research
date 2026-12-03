"""Desktop-only worker for a synchronous recording sink; no camera or audio device IO."""
from threading import Condition, Lock, Thread, current_thread

from a7c_200_desktop import SingleShotRecorder
from a7c_200_full_press import FullPressRecorder


class _QueuedPlayer:
    """A sink must return after finishing with its sample. disable() waits for that return."""

    def __init__(self, sink, recorder):
        self._sink = sink
        self._recorder = recorder
        self._condition = Condition()
        self._lifecycle = Lock()
        self._worker = None
        self._running = False
        self.last_error = None

    @property
    def enabled(self):
        with self._condition:
            return self._running

    @property
    def dropped_full(self):
        with self._condition:
            return self._recorder.dropped_full

    def _enable(self, sample, expected_sha256, **state):
        if current_thread() is self._worker:
            raise RuntimeError("the sink cannot manage its own worker")
        sample = bytes(sample)
        with self._lifecycle, self._condition:
            if self._worker is not None and not self._running:
                raise RuntimeError("disable the failed session before restarting")
            self._recorder.enable(sample, expected_sha256, **state)
            if self._running:
                return
            self.last_error = None
            self._running = True
            self._worker = Thread(target=self._consume, args=(sample,), name="a7c-desktop-player")
            try:
                self._worker.start()
            except RuntimeError:
                self._running = False
                self._worker = None
                self._recorder.disable()
                raise

    def _observe(self, *event):
        with self._condition:
            if self._recorder.observe(*event):
                self._condition.notify()
                return True
            return False

    def disable(self):
        self.try_disable(timeout=None)

    def try_disable(self, timeout=0):
        """Close the queue immediately. Retain the worker reference until the sink returns."""
        if current_thread() is self._worker:
            raise RuntimeError("the sink cannot join its own worker")
        with self._lifecycle:
            with self._condition:
                self._running = False
                self._recorder.disable()
                self._condition.notify()
            if self._worker is not None:
                self._worker.join(timeout)
                if self._worker.is_alive():
                    return False
                self._worker = None
            return True

    def _consume(self, sample):
        while True:
            with self._condition:
                while self._running:
                    request = self._recorder.take_request()
                    if request is not None:
                        break
                    self._condition.wait()
                else:
                    return
            try:
                self._sink(request, sample)
            except Exception as error:
                with self._condition:
                    self.last_error = f"{type(error).__name__}: {error}"
                    self._running = False
                    self._recorder.disable()
                return


class DesktopPlayer(_QueuedPlayer):
    """Original exposure-paired desktop player."""

    def __init__(self, sink, capacity=4):
        super().__init__(sink, SingleShotRecorder(capacity))

    def enable(self, sample, expected_sha256):
        self._enable(sample, expected_sha256)

    def begin_attempt(self):
        with self._condition:
            return self._recorder.begin_attempt()

    def cancel(self, attempt):
        with self._condition:
            self._recorder.cancel(attempt)

    def observe(self, attempt, source, destination, packet):
        self._observe(attempt, source, destination, packet)


class FullPressPlayer(_QueuedPlayer):
    """Queue audio from a dedicated full-press subscription and run it off the input thread."""

    def __init__(self, sink, handle, capacity=4):
        super().__init__(sink, FullPressRecorder(handle, capacity))

    def enable(self, sample, expected_sha256, *, initially_down):
        self._enable(sample, expected_sha256, initially_down=initially_down)

    def observe(self, handle, event):
        return self._observe(handle, event)
