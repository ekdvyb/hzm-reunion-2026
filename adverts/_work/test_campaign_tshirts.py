import os
import unittest

import campaign_tshirts as ct


class TestScaffolding(unittest.TestCase):
    def test_fonts_exist(self):
        for name in ("ArchivoBlack.ttf", "CormorantGaramond.ttf", "Montserrat.ttf", "Montserrat-Bold.ttf"):
            self.assertTrue(os.path.isfile(os.path.join(ct.FONTS, name)), name)

    def test_fit_font_shrinks_long_text(self):
        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        f = ct.fit_font(d, "HARARE ZIMBABWE MISSION", ct.ARCHIVO, 900)
        self.assertLessEqual(ct.text_width(d, "HARARE ZIMBABWE MISSION", f), 900)

    def test_scene_roundtrip(self):
        s = ct.Scene().text("2026", 100, 200, 300, ct.GOLD, ct.ARCHIVO)
        self.assertEqual(len(s.items), 1)
        self.assertEqual(s.items[0]["text"], "2026")

    def test_svg_matches_scene(self):
        s = ct.Scene().text("2026", 100, 200, 300, ct.GOLD, ct.ARCHIVO)
        path = os.path.join(ct.ROOT, "svg-check.svg")
        ct.render_svg(s, path)
        xml = ct.Path(path).read_text(encoding="utf-8")
        self.assertIn("#E5AB3E", xml)
        self.assertIn(">2026<", xml)
        self.assertEqual(xml.count("<text"), 1)
        os.remove(path)

    def test_mark_uses_source_bytes(self):
        s = ct.Scene().mark(100, 200, 300, ct.MONOGRAM_GOLD)
        path = os.path.join(ct.ROOT, "mark-check.svg")
        ct.render_svg(s, path)
        xml = ct.Path(path).read_text(encoding="utf-8")
        self.assertIn(ct.mark_base64(ct.MONOGRAM_GOLD), xml)
        os.remove(path)


if __name__ == "__main__":
    unittest.main()
