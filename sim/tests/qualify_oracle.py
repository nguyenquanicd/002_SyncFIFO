"""Known-answer qualification of the specification-derived FIFO predictor."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "models"))
from sfifo_vectors import Batch, Fifo, Inputs


def request(write=False, read=False, word=0, hard=False, soft=False):
    return Inputs(hard, hard, soft, write, read, word, 2, 0)


class OracleTests(unittest.TestCase):
    def test_busy_timing_profiles_differ_at_request_acceptance(self):
        immediate = Fifo(2, 0, "same-edge")
        delayed = Fifo(2, 0, "one-edge-late")
        self.assertTrue(immediate.step(request(soft=True), True, False)[2][3])
        self.assertFalse(delayed.step(request(soft=True), True, False)[2][3])
        self.assertTrue(delayed.step(request(), True, False)[2][3])

    def test_coincident_write_is_not_visible_on_same_edge(self):
        for retime in (0, 1):
            fifo = Fifo(2, retime)
            _, _, after, _ = fifo.step(request(write=True, word=0xA5), True, True)
            self.assertTrue(after[4])
            for delay in range(retime):
                _, _, after, _ = fifo.step(request(), False, True)
                self.assertTrue(after[4], delay)
            _, _, after, word = fifo.step(request(), False, True)
            self.assertFalse(after[4])
            self.assertEqual(word, 0xA5)

    def test_full_reject_and_order(self):
        fifo = Fifo(2, 0)
        fifo.step(request(write=True, word=0x41), True, False)
        _, _, after, _ = fifo.step(request(write=True, word=0x42), True, False)
        self.assertTrue(after[0])
        _, _, after, _ = fifo.step(request(write=True, word=0x55), True, False)
        self.assertTrue(after[2])
        fifo.step(request(), False, True)
        for expected in (0x41, 0x42):
            before, word, _, _ = fifo.step(request(read=True), False, True)
            self.assertFalse(before[4])
            self.assertEqual(expected, word)
        _, _, after, _ = fifo.step(request(read=True), False, True)
        self.assertTrue(after[6])

    def test_reset_discards_old_data_without_erasing_storage(self):
        fifo = Fifo(2, 0)
        fifo.step(request(write=True, word=0x41), True, False)
        fifo.step(request(hard=True), True, True)
        before, _, _, _ = fifo.step(request(), False, True)
        self.assertTrue(before[4])
        self.assertEqual(fifo.memory[0], 0x41)
        self.assertFalse(fifo.words)

    def test_negative_order_mutation_raises(self):
        fifo = Fifo(2, 0)
        fifo.step(request(write=True, word=0x41), True, False)
        fifo.step(request(), False, True)
        fifo.read_word = 0xFF
        with self.assertRaisesRegex(ValueError, "ordering"):
            fifo.step(request(read=True), False, True)

    def test_batch_reproducibility(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for test, retime in (("TEST-012", 0), ("TEST-010", 1)):
                first, second = folder / f"{test}.first", folder / f"{test}.second"
                count = Batch(5, 32, retime, (3, 2), 0, 17).generate(first, test)
                self.assertGreater(count, 500)
                self.assertEqual(count, Batch(5, 32, retime, (3, 2), 0, 17).generate(second, test))
                self.assertEqual(first.read_bytes(), second.read_bytes())
                self.assertTrue(first.read_bytes().endswith(b"END\n"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
