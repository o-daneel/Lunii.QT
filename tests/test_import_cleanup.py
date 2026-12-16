import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PySide6.QtCore import QObject

from pkg.api.device_flam import FlamDevice
from pkg.api.device_lunii import LuniiDevice


def bare_device(device_class, mount_point):
    """A device on a mount point, without parsing any metadata file."""
    device = device_class.__new__(device_class)
    QObject.__init__(device)
    device.mount_point = mount_point
    return device


class ImportCleanupTest(unittest.TestCase):
    def run_import(self, device_class, outcome):
        with tempfile.TemporaryDirectory() as mount_point:
            stories_dir = Path(mount_point, device_class.STORIES_BASEDIR)
            Path(stories_dir, "existing").mkdir(parents=True)

            def fake_import(device, story_path):
                Path(stories_dir, "new").joinpath("sf").mkdir(parents=True)
                if outcome == "raise":
                    raise ValueError("broken thumbnail")
                return outcome

            mangled = f"_{device_class.__name__}__import_archive"
            device = bare_device(device_class, mount_point)
            with mock.patch.object(device_class, mangled, fake_import):
                try:
                    result = device.import_story("story.zip")
                except ValueError:
                    result = "raised"
            return result, sorted(os.listdir(stories_dir))

    def test_failed_import_leaves_no_story_folder(self):
        for device_class in (FlamDevice, LuniiDevice):
            for outcome, expected in (("raise", "raised"), (False, False), (None, None)):
                with self.subTest(device=device_class.__name__, outcome=outcome):
                    result, folders = self.run_import(device_class, outcome)
                    self.assertEqual(result, expected)
                    self.assertEqual(folders, ["existing"])

    def test_successful_import_keeps_its_folder(self):
        for device_class in (FlamDevice, LuniiDevice):
            with self.subTest(device=device_class.__name__):
                result, folders = self.run_import(device_class, True)
                self.assertTrue(result)
                self.assertEqual(folders, ["existing", "new"])


if __name__ == "__main__":
    unittest.main()
