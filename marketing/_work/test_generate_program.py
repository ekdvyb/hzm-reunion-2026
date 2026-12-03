import os
import unittest

from PIL import Image

import generate_program as gp


class TestProgramme(unittest.TestCase):
    def test_schedule_starts_and_finishes_as_requested(self):
        self.assertEqual(gp.PROGRAMME[0][0], "09:00\u201310:00")
        self.assertEqual(gp.PROGRAMME[-1][0], "17:00")
        self.assertIn("Chikonoganda", gp.PROGRAMME[0][1])
        self.assertEqual(gp.PROGRAMME[0][3], True)  # memorial is optional

    def test_times_are_in_order(self):
        minutes = []
        for time, *_ in gp.PROGRAMME:
            start = time.split("\u2013")[0]
            h, m = start.split(":")
            minutes.append(int(h) * 60 + int(m))
        self.assertEqual(minutes, sorted(minutes))

    def test_poster_and_brochure_are_final_size(self):
        expected = {
            "program-poster-a3-3508x4961.png": (3508, 4961),
            "program-brochure-p1-a4-2480x3508.png": (2480, 3508),
            "program-brochure-p2-a4-2480x3508.png": (2480, 3508),
            "program-brochure-p3-a4-2480x3508.png": (2480, 3508),
            "program-brochure-p4-a4-2480x3508.png": (2480, 3508),
        }
        for name, size in expected.items():
            path = os.path.join(gp.OUT, name)
            self.assertTrue(os.path.isfile(path), name)
            with Image.open(path) as im:
                self.assertEqual(im.size, size, name)

    def test_pdfs_exist(self):
        for name in ("HZM-Reunion-2026-Programme-Poster-A3.pdf",
                     "HZM-Reunion-2026-Programme-Brochure-A4.pdf"):
            path = os.path.join(gp.OUT, name)
            self.assertTrue(os.path.isfile(path), name)
            self.assertGreater(os.path.getsize(path), 100_000, name)


if __name__ == "__main__":
    unittest.main()
