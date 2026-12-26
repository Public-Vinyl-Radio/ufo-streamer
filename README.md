# UFO Streamer

Software for turning a Raspberry Pi and a USB audio interface into a networked streamer for a hi-fi or vinyl setup: AirPlay playback, vinyl capture and recording, preamp and amp control, and MQTT status for Home Assistant.

**Status:** being extracted from a personal home setup, one part at a time. The capture and recording code is here, but there is no installer yet. See the [plan](docs/plan.md) for what comes next.

| Folder | Contents |
| --- | --- |
| `capture/` | Python services for level detection, WAV recording, archiving and uploads |
| `docs/` | [Capture settings and MQTT topics](docs/capture.md), [extraction plan](docs/plan.md) |

Related: [field-recorder](https://github.com/Public-Vinyl-Radio/field-recorder), a standalone portable recorder.

## Run the tests

This needs [uv](https://docs.astral.sh/uv/) and `rsync`. On Linux, also install `libportaudio2`.

```sh
PYTHONPATH=capture uv run --no-project --python 3.13 --with-requirements capture/requirements.txt \
  python -m unittest discover -s capture/tests
```

## License

[MIT](LICENSE)
