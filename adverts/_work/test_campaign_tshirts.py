import os
import re
import unittest

import campaign_tshirts as ct


def setUpModule():
    ct.main()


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


class TestDesigns(unittest.TestCase):
    def test_all_designs_have_two_sides(self):
        from PIL import Image, ImageDraw
        self.assertEqual(len(ct.DESIGNS), 16)
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for design in ct.DESIGNS:
            for side in ("front", "back"):
                s = ct.build_scene(design["id"], side)
                self.assertGreater(len(s.items), 0)
                self.assertTrue(all(0 <= it.get("x", 0) <= 3600 for it in s.items))
                for it in s.items:
                    if it["kind"] == "text":
                        f = ct.font(it["font"], it["size"])
                        self.assertLessEqual(
                            ct.text_width(d, it["text"], f, it.get("tracking", 0)), 3600)

    def test_copy_is_approved(self):
        allowed = set("HZM DEC #HZMReunion2026 #ComeAndBeTogetherAgain "
                      "#HarareZimbabweMission".upper().split())
        for value in ct.EVENT.values():
            if isinstance(value, str):
                allowed.update(value.upper().replace(".", "").split())
        for design in ct.DESIGNS:
            for side in ("front", "back"):
                for it in ct.build_scene(design["id"], side).items:
                    for word in it.get("text", "").upper().replace(".", "").split():
                        self.assertIn(word, allowed)


class TestOutputs(unittest.TestCase):
    def test_all_outputs_exist_and_are_print_ready(self):
        from PIL import Image
        for d in ct.DESIGNS:
            for side in ("front", "back"):
                stem = f"{d['id']:02d}-{d['name']}-{side}"
                png = os.path.join(ct.OUT, "print-png", stem + ".png")
                svg = os.path.join(ct.OUT, "svg", stem + ".svg")
                self.assertTrue(os.path.isfile(png))
                self.assertTrue(os.path.isfile(svg))
                with Image.open(png) as im:
                    self.assertEqual(im.size, (3600, 4200))
                    self.assertEqual(im.mode, "RGBA")
                    self.assertEqual(tuple(round(v) for v in im.info["dpi"]), (300, 300))
                    self.assertEqual(im.getpixel((0, 0))[3], 0)
                self.assertIn("<svg", ct.Path(svg).read_text(encoding="utf-8"))


class TestSvgMasters(unittest.TestCase):
    def test_svg_marks_keep_source_aspect(self):
        from PIL import Image
        for d in ct.DESIGNS:
            for side in ("front", "back"):
                stem = f"{d['id']:02d}-{d['name']}-{side}"
                marks = [it for it in ct.build_scene(d["id"], side).items
                         if it["kind"] == "mark"]
                if not marks:
                    continue
                xml = ct.Path(ct.OUT / "svg" / (stem + ".svg")).read_text(encoding="utf-8")
                images = re.findall(r"<image[^>]*>", xml)
                self.assertEqual(len(images), len(marks), stem)
                for tag, it in zip(images, marks):
                    w = float(re.search(r'width="([\d.]+)"', tag).group(1))
                    h = float(re.search(r'height="([\d.]+)"', tag).group(1))
                    with Image.open(it["path"]) as src:
                        self.assertAlmostEqual(h / w, src.height / src.width,
                                               places=3, msg=stem)

    def test_svg_embeds_fonts_and_bold_weight(self):
        for d in ct.DESIGNS:
            for side in ("front", "back"):
                stem = f"{d['id']:02d}-{d['name']}-{side}"
                xml = ct.Path(ct.OUT / "svg" / (stem + ".svg")).read_text(encoding="utf-8")
                items = ct.build_scene(d["id"], side).items
                used = {it["font"] for it in items if it["kind"] == "text"}
                self.assertEqual(xml.count("@font-face"), len(used), stem)
                for path in used:
                    self.assertIn(ct.mark_base64(path), xml, stem)
                for it in items:
                    if it["kind"] == "text" and it["font"] == ct.MBOLD:
                        self.assertIn('font-weight="700"', xml, stem)


if __name__ == "__main__":
    unittest.main()
