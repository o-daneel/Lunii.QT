import unittest

from pkg.api.constants import FLAM_V1
from pkg.ierWorker import ACTION_EXPORT, ACTION_IMPORT, ACTION_REMOVE, ierWorker


class FakeStory:
    def __init__(self, name):
        self.name = name


class FakeStories:
    def get_story(self, str_uuid):
        return FakeStory(f"story {str_uuid}")


class FakeDevice:
    """Fails on item 'bad' by raising, on item 'no' by returning False."""
    device_version = FLAM_V1
    stories = FakeStories()

    def __init__(self):
        self.calls = []

    def _run(self, item):
        self.calls.append(item)
        if item == "bad":
            raise ValueError("broken archive")
        return item != "no"

    def import_story(self, path):
        return self._run(path)

    def export_story(self, str_uuid, out_dir):
        return self._run(str_uuid) and f"{out_dir}/{str_uuid}.zip"

    def remove_story(self, str_uuid):
        return self._run(str_uuid)


class BatchTest(unittest.TestCase):
    items = ["a", "bad", "no", "b"]

    def run_task(self, action, task):
        device = FakeDevice()
        worker = ierWorker(device, action, list(self.items), out_dir="out")
        messages = []
        worker.signal_message.connect(messages.append)
        getattr(worker, task)()
        return device, messages

    def test_import_goes_on_after_a_failing_item(self):
        device, messages = self.run_task(ACTION_IMPORT, "_task_import")
        self.assertEqual(device.calls, self.items)
        self.assertTrue(any("broken archive" in m for m in messages))
        self.assertTrue(any("2 failed : bad, no" in m for m in messages))
        self.assertIn("Import done : 2/4", messages[-1])

    def test_export_goes_on_after_a_failing_item(self):
        device, messages = self.run_task(ACTION_EXPORT, "_task_export")
        self.assertEqual(device.calls, self.items)
        self.assertTrue(any("2 failed : story bad, story no" in m for m in messages))
        self.assertIn("Export done : 2/4", messages[-1])

    def test_remove_goes_on_after_a_failing_item(self):
        device, messages = self.run_task(ACTION_REMOVE, "_task_remove")
        self.assertEqual(device.calls, self.items)
        self.assertTrue(any("2 failed : story bad, story no" in m for m in messages))
        self.assertIn("2 stories removed", messages[-1])


if __name__ == "__main__":
    unittest.main()
