import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from uuid import UUID

from pkg.api import stories

STORY_UUID = UUID("c0020e66-9d96-4ad0-b648-64f137603551")


class ThirdPartyDbTest(unittest.TestCase):
    def add_story(self, entries, title, desc):
        with tempfile.TemporaryDirectory() as cfg_dir:
            db_file = str(Path(cfg_dir, "third-party.db"))
            Path(db_file).write_text(json.dumps(entries), encoding="utf-8")
            with mock.patch.object(stories, "FILE_THIRD_PARTY_DB", db_file), \
                 mock.patch.object(stories, "FILE_OFFICIAL_DB", str(Path(cfg_dir, "official.db"))), \
                 mock.patch.object(stories, "DB_OFFICIAL", {}), \
                 mock.patch.object(stories, "DB_THIRD_PARTY", {}):
                stories.thirdparty_db_add_story(STORY_UUID, title, desc)
                story = stories.Story(STORY_UUID)
                return story.name, story.desc

    def test_archive_without_title_keeps_the_known_one(self):
        known = {str(STORY_UUID): {"uuid": str(STORY_UUID), "title": "Kilimax", "description": "15 stories"}}
        self.assertEqual(self.add_story(known, None, None), ("Kilimax", "15 stories"))

    def test_archive_title_replaces_the_known_one(self):
        known = {str(STORY_UUID): {"uuid": str(STORY_UUID), "title": "Kilimax", "description": "15 stories"}}
        self.assertEqual(self.add_story(known, "Kilimax 2022", "new"), ("Kilimax 2022", "new"))

    def test_unknown_story_without_title_stays_unknown(self):
        self.assertEqual(self.add_story({}, None, None)[0], stories.STORY_UNKNOWN)


if __name__ == "__main__":
    unittest.main()
