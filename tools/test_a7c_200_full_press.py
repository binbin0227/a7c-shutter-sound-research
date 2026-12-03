"""Portable ILCE-7C full-press tests. No firmware, speakers or camera required."""
from itertools import product
import struct
from threading import Event, Thread, get_ident
import unittest

from a7c_200_desktop_player import FullPressPlayer
from a7c_200_full_press import FullPressRecorder, S2
from a7c_test_tone import custom_tone, TONE_SHA


HANDLE = 2
SAMPLE = custom_tone()


def packet(down, code=S2):
    return struct.pack("<6I", code, 0, down, 0x7fffffff, 1, 0)


class FullPressTests(unittest.TestCase):
    def recorder(self, initially_down=False, capacity=4):
        recorder = FullPressRecorder(HANDLE, capacity)
        recorder.enable(SAMPLE, TONE_SHA, initially_down=initially_down)
        return recorder

    def test_every_six_event_sequence(self):
        # Both S1 phases, both S2 phases and arbitrary repeats in every position.
        half = 0x15010020
        events = ((half, 0), (half, 1), (S2, 0), (S2, 1))
        for sequence in product(events, repeat=6):
            recorder = self.recorder()
            previous = 0
            expected = 0
            for code, down in sequence:
                if code == S2:
                    expected += int(previous == 0 and down == 1)
                    previous = down
                recorder.observe(HANDLE, packet(down, code))
            requests = list(iter(recorder.take_request, None))
            self.assertEqual([r.number for r in requests], list(range(1, expected + 1)), sequence)

    def test_bad_payload_and_foreign_release_cannot_rearm(self):
        recorder = self.recorder()
        self.assertTrue(recorder.observe(HANDLE, packet(1)))
        for handle, event in ((1, packet(0)), (HANDLE, packet(0)[:-1]), (HANDLE, packet(0)+b'x'),
                              (HANDLE, packet(8)), (HANDLE, packet(0, code=0x15010020))):
            self.assertFalse(recorder.observe(handle, event))
        self.assertFalse(recorder.observe(HANDLE, packet(1)))
        self.assertEqual(recorder.take_request().sample_sha256, TONE_SHA)
        self.assertIsNone(recorder.take_request())

    def test_held_or_unknown_at_activation_waits_for_release(self):
        for initial in (True, None):
            recorder = self.recorder(initial)
            self.assertFalse(recorder.observe(HANDLE, packet(1)))
            recorder.enable(SAMPLE, TONE_SHA, initially_down=False)
            self.assertFalse(recorder.observe(HANDLE, packet(1)))
            self.assertFalse(recorder.observe(HANDLE, packet(0)))
            self.assertTrue(recorder.observe(HANDLE, packet(1)))

    def test_disable_discards_pending_and_failed_prepare_is_silent(self):
        recorder = self.recorder()
        self.assertTrue(recorder.observe(HANDLE, packet(1)))
        recorder.disable()
        self.assertIsNone(recorder.take_request())
        with self.assertRaises(ValueError):
            recorder.enable(b'bad', TONE_SHA, initially_down=False)
        self.assertFalse(recorder.observe(HANDLE, packet(1)))

    def test_full_queue_drops_once_and_recovers_after_release(self):
        recorder = self.recorder(capacity=1)
        for down in (1, 0, 1, 1, 1):
            recorder.observe(HANDLE, packet(down))
        self.assertEqual(recorder.dropped_full, 1)
        self.assertEqual(recorder.take_request().number, 1)
        self.assertFalse(recorder.observe(HANDLE, packet(1)))
        recorder.observe(HANDLE, packet(0))
        self.assertTrue(recorder.observe(HANDLE, packet(1)))
        self.assertEqual(recorder.take_request().number, 3)

    def test_slow_audio_does_not_hold_input_and_stop_joins(self):
        entered, release = Event(), Event()
        calls = []

        def sink(request, sample):
            calls.append((get_ident(), request.number, sample))
            entered.set()
            if not release.wait(5):
                raise TimeoutError("test did not release sink")

        player = FullPressPlayer(sink, HANDLE, capacity=1)
        player.enable(SAMPLE, TONE_SHA, initially_down=False)
        try:
            self.assertTrue(player.observe(HANDLE, packet(1)))
            self.assertTrue(entered.wait(3))
            player.observe(HANDLE, packet(0))
            self.assertTrue(player.observe(HANDLE, packet(1)))
            player.observe(HANDLE, packet(0))
            self.assertFalse(player.observe(HANDLE, packet(1)))
            self.assertEqual(player.dropped_full, 1)
            stop = Thread(target=player.disable)
            stop.start()
            # Wait for the queue to be closed, an observable condition, before unblocking the sink.
            with player._condition:
                self.assertTrue(player._condition.wait_for(lambda: not player._running, timeout=3))
            self.assertTrue(stop.is_alive())
            release.set()
            stop.join(3)
            self.assertFalse(stop.is_alive())
        finally:
            release.set()
            player.disable()
        self.assertEqual([(n, data) for _, n, data in calls], [(1, SAMPLE)])
        self.assertNotEqual(calls[0][0], get_ident())
        self.assertIsNone(player.last_error)

    def test_audio_error_stays_in_worker_and_closes_session(self):
        called = Event()

        def sink(_request, _data):
            called.set()
            raise ValueError("fixture sink failed")

        player = FullPressPlayer(sink, HANDLE)
        player.enable(SAMPLE, TONE_SHA, initially_down=False)
        try:
            self.assertTrue(player.observe(HANDLE, packet(1)))
            self.assertTrue(called.wait(3))
            player._worker.join(3)
            self.assertFalse(player.enabled)
            self.assertFalse(player.observe(HANDLE, packet(0)))
            self.assertFalse(player.observe(HANDLE, packet(1)))
            self.assertIn("fixture sink failed", player.last_error)
        finally:
            player.disable()


if __name__ == "__main__":
    unittest.main(verbosity=2)
