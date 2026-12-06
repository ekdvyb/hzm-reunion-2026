import os
import unittest

from PIL import Image

import generate_thank_you as gt


class TestThankYouNotice(unittest.TestCase):
    def test_body_drops_the_singing(self):
        body = " ".join(gt.BODY).lower()
        self.assertNotIn("singing", body)
        self.assertIn("thank you", body)

    def test_committee_is_listed_in_order(self):
        self.assertEqual([name for name, _ in gt.COMMITTEE], [
            "Chairman Mukwaira",
            "President Bomba",
            "Kirth Chauya",
            "Samantha Chauya",
            "Tawanda and Cathy Mack",
            "Elvis Kwaramba",
            "Brandon Gundani",
        ])

    def test_outputs_are_final_size(self):
        png = os.path.join(gt.OUT, "thank-you-notice-2480x3508.png")
        with Image.open(png) as im:
            self.assertEqual(im.size, gt.A4)
        pdf = os.path.join(gt.OUT, "HZM-Reunion-2026-Thank-You-Notice.pdf")
        self.assertGreater(os.path.getsize(pdf), 100_000)


if __name__ == "__main__":
    unittest.main()
