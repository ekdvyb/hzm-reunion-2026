import unittest

from PIL import Image

import campaign_tshirt_mockups as cm
import campaign_tshirts as ct


class TestGarmentMockups(unittest.TestCase):
    def test_uses_house_shirt_mask(self):
        self.assertIs(cm._tee_mask.__module__, "campaign_digital")

    def test_generates_all_previews(self):
        cm.main()
        files = list((cm.MOCK_OUT / "garment").glob("*.png"))
        self.assertEqual(len(files), 64)
        for d in ct.DESIGNS:
            for side in ("front", "back"):
                for colour in ("cream", "forest"):
                    p = (cm.MOCK_OUT / "garment" /
                         f"{d['id']:02d}-{d['name']}-{side}-{colour}.png")
                    self.assertTrue(p.is_file(), str(p))
                    with Image.open(p) as im:
                        self.assertEqual(im.size, (2000, 2400))
        for name in ("00-contact-cream.png", "00-contact-forest.png"):
            self.assertTrue((cm.MOCK_OUT / name).is_file())

    def test_preview_uses_its_named_artwork_and_colourway(self):
        a = cm.render_mockup(1, "front", True)
        b = cm.render_mockup(2, "front", True)
        c = cm.render_mockup(1, "front", False)
        self.assertNotEqual(a.tobytes(), b.tobytes())
        self.assertNotEqual(a.tobytes(), c.tobytes())


class TestOnModelPreviews(unittest.TestCase):
    def test_on_model_photos_exist(self):
        for name in ("01-crest-cream-model.png", "03-sunburst-forest-model.png"):
            p = cm.MOCK_OUT / "on-model" / name
            self.assertTrue(p.is_file(), str(p))
            with Image.open(p) as im:
                self.assertGreater(im.width, 700)
                self.assertGreater(im.height, 700)

    def test_readme_labels_photos_as_illustrative(self):
        text = (cm.MOCK_OUT / "README.md").read_text(encoding="utf-8")
        self.assertIn("illustrative", text)
        self.assertIn("00-contact-cream.png", text)
