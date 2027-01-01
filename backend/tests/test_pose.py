from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from app.cv import pose


@pytest.fixture
def video(tmp_path):
    """A 3-second video at 20 fps, where frame n is a flat gray of brightness 4n."""
    path = str(tmp_path / "clip.avi")
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 20, (64, 48))
    assert writer.isOpened()
    for n in range(60):
        writer.write(np.full((48, 64, 3), 4 * n, np.uint8))
    writer.release()
    return path


@pytest.fixture
def seen(monkeypatch):
    """Swap MediaPipe for a fake that only writes down which frames it was shown."""
    frames = []

    class FakeLandmarker:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def detect_for_video(self, image, timestamp_ms):
            frames.append(round(image.mean() / 4))
            point = SimpleNamespace(x=0.5, y=0.5, z=0.0, visibility=1.0)
            return SimpleNamespace(pose_landmarks=[[point] * 33])

    # A real mp.Image loads MediaPipe's graphics libraries, which CI doesn't have.
    monkeypatch.setattr(pose.mp, "Image", lambda image_format, data: data)
    monkeypatch.setattr(pose, "BaseOptions", lambda **kwargs: None)
    monkeypatch.setattr(pose.vision, "PoseLandmarkerOptions", lambda **kwargs: None)
    monkeypatch.setattr(pose.vision.PoseLandmarker, "create_from_options", lambda options: FakeLandmarker())
    return frames


def test_only_looks_at_the_trimmed_part(video, seen):
    clip = pose.extract_landmarks(video, "model", end=2.0, start=0.5)
    assert seen == list(range(10, 40))
    assert clip["landmarks"].shape == (30, 33, 4)
    assert clip["first_frame"] == 10
    assert clip["timestamps_ms"][0] == 500
    assert clip["duration"] == 3.0  # the whole video, not just the part we used


def test_no_times_uses_the_whole_video(video, seen):
    clip = pose.extract_landmarks(video, "model")
    assert seen == list(range(60))
    assert clip["first_frame"] == 0


def test_end_past_the_video_stops_at_the_last_frame(video, seen):
    assert len(pose.extract_landmarks(video, "model", end=99)["landmarks"]) == 60


@pytest.mark.parametrize("start, end", [(1.0, 1.0), (2.0, 1.0), (99, None)])
def test_nothing_left(video, seen, start, end):
    with pytest.raises(ValueError, match="nothing left after trimming"):
        pose.extract_landmarks(video, "model", end=end, start=start)
    assert seen == []
