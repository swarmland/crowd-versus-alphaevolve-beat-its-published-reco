from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from elite_search import Elite, advance, load_checkpoint, ranked, save_checkpoint


def entry(value):
    return Elite(str(value).encode("ascii"), Fraction(value))


class EliteSearchTests(unittest.TestCase):
    def test_distinct_elites_have_stable_exact_order_and_capacity(self):
        original = entry(5)
        tied = Elite(b"5/1", Fraction(5))
        better = entry(6)
        worse = entry(4)
        first = ranked([original, tied, worse, better, original], 3, False)
        second = ranked([worse, original, better, tied], 3, False)
        self.assertEqual(first, second)
        self.assertEqual(first[0], better)
        self.assertCountEqual(first[1:], [original, tied])
        self.assertEqual(ranked([original, better, worse], 1, True), [worse])

    def test_checkpoint_resume_and_corruption(self):
        settings = {"seed": 12, "trials": 4, "capacity": 3, "minimize": False}

        def mutation(task):
            seed, parent = task
            return entry(parent.score + seed % 5) if seed % 2 else None

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checkpoint.json"
            with ThreadPoolExecutor(max_workers=1) as serial:
                first = advance([entry(3)], 1, settings, serial, mutation)
                continuous = advance(first, 2, settings, serial, mutation)
            save_checkpoint(path, settings, 1, first)
            generation, resumed = load_checkpoint(path, settings, lambda p: Fraction(p.read_text()))
            with ThreadPoolExecutor(max_workers=3) as parallel:
                self.assertEqual(advance(resumed, generation + 1, settings, parallel, mutation), continuous)
            bad_settings = dict(settings, seed=13)
            with self.assertRaisesRegex(ValueError, "settings differ"):
                load_checkpoint(path, bad_settings, lambda p: Fraction(p.read_text()))
            saved = json.loads(path.read_text())
            original = saved["elites"][0].copy()
            for field, diagnostic in (("score", "exact score"), ("certificate", "digest")):
                saved["elites"][0] = dict(original, **{field: "999"})
                path.write_text(json.dumps(saved))
                with self.assertRaisesRegex(ValueError, diagnostic):
                    load_checkpoint(path, settings, lambda p: Fraction(p.read_text()))
