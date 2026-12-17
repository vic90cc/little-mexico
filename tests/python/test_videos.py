import json
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
VIDEOS = {"A1-plaza-es": 15, "B1-palabras-en": 20, "A2-roots-en": 15, "B2-words-en": 15}


def test_generator_uses_only_local_files():
    html = (ROOT / "tools/video/ad.html").read_text(encoding="utf-8")
    assert "http://" not in html and "https://" not in html
    # Rótulo de concepto y cierre honesto en ambos idiomas
    for s in ("CONCEPTO", "CONCEPT", "la app aún no existe", "the app doesn't exist yet"):
        assert s in html
    for banned in ("descárgala", "download now", "solo hoy", "garantiza", "proven"):
        assert banned.lower() not in html.lower()


@pytest.mark.skipif(shutil.which("ffprobe") is None, reason="ffprobe no instalado")
@pytest.mark.parametrize("vid,dur", VIDEOS.items())
def test_video_format(vid, dur):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_type:format=duration",
                          "-of", "json", str(ROOT / f"content/video/{vid}.mp4")], capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    assert (v["width"], v["height"]) == (1080, 1920)
    assert abs(float(info["format"]["duration"]) - dur) < 0.2
    assert not [s for s in info["streams"] if s["codec_type"] == "audio"]  # sin audio todavía (voz pendiente)
