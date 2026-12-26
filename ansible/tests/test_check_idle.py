import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "roles/capture/files/check_idle.py"
spec = importlib.util.spec_from_file_location("check_idle", SCRIPT)
check_idle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_idle)


class RecordingOpenTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.app = Path(temporary.name) / "app"
        self.recordings = self.app / "recordings"
        self.recordings.mkdir(parents=True)
        self.proc = Path(temporary.name) / "proc/123"
        (self.proc / "fd").mkdir(parents=True)
        (self.proc / "environ").write_bytes(f"RECORDINGS_DIR={self.recordings}\0".encode())

    def opens(self, path):
        (self.proc / "fd/1").symlink_to(path)
        return check_idle.recording_open(self.proc)

    def test_open_recording_is_found(self):
        self.assertTrue(self.opens(self.recordings / "audio-20260101-120000.wav.part"))

    def test_relative_folder_is_resolved_from_the_working_directory(self):
        (self.proc / "environ").write_bytes(b"RECORDINGS_DIR=./recordings\0")
        (self.proc / "cwd").symlink_to(self.app, target_is_directory=True)
        self.assertTrue(self.opens(self.recordings / "audio.wav.part"))

    def test_groovenet_window_is_ignored(self):
        self.assertFalse(self.opens(self.app / "groovenet-spool/.window.wav.part"))

    def test_folder_with_the_same_prefix_is_ignored(self):
        self.assertFalse(self.opens(self.app / "recordings-other/audio.wav.part"))

    def test_finished_recording_is_ignored(self):
        self.assertFalse(self.opens(self.recordings / "audio.wav"))

    def test_stopped_service_is_idle(self):
        self.assertFalse(check_idle.recording_open(self.proc.parent / "0"))


if __name__ == "__main__":
    unittest.main()
