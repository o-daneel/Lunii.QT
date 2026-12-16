import unittest
from io import BytesIO

from PIL import Image

from pkg.api.convert_image import image_to_liff, thumbnail_to_liff


def png_bytes(mode, size=(40, 30)):
    buffer = BytesIO()
    Image.new(mode, size).save(buffer, format="PNG" if mode != "CMYK" else "JPEG")
    return buffer.getvalue()


class ImageToLiffTest(unittest.TestCase):
    def test_every_png_mode_is_converted(self):
        for mode in ("RGB", "RGBA", "L", "P", "LA", "1", "CMYK"):
            with self.subTest(mode=mode):
                liff = image_to_liff(png_bytes(mode))
                self.assertEqual(liff[:4], b"liff")
                # header 13 bytes, 3 bytes per pixel, footer 8 bytes
                width = int.from_bytes(liff[4:8], "big")
                height = int.from_bytes(liff[8:12], "big")
                self.assertEqual(len(liff), 13 + 3 * width * height + 8)


class ThumbnailToLiffTest(unittest.TestCase):
    def test_valid_picture_is_used(self):
        liff, is_placeholder = thumbnail_to_liff(png_bytes("P"))
        self.assertFalse(is_placeholder)
        self.assertEqual(liff, image_to_liff(png_bytes("P")))

    def test_missing_or_broken_picture_gives_placeholder(self):
        for data in (None, b"", b"not an image"):
            with self.subTest(data=data):
                liff, is_placeholder = thumbnail_to_liff(data)
                self.assertTrue(is_placeholder)
                self.assertEqual(liff[:4], b"liff")


if __name__ == "__main__":
    unittest.main()
