# Capture and recording

`audio_activity.py` reads one stereo pair from a USB audio interface and shares it with everything that needs audio:

```
USB interface -> audio_activity.py -> level detection -> MQTT active/inactive
                                   -> WAV recording   -> recording_archive.py -> another machine
                                   -> Groovenet ingest (optional)
                                   -> live forwarding (optional)
```

| File | Purpose |
| --- | --- |
| `audio_activity.py` | Capture, level detection, recording and MQTT control |
| `groovenet_ingest.py` | Saves fixed-length mono windows to disk and uploads them in order |
| `live_audio.py` | Sends live PCM to a network receiver. The receiver is not in this repository. |
| `recording_archive.py` | Copies finished recordings over SSH. Run it on a timer. |

## Install

Use Raspberry Pi OS or another Debian-based system. Ansible connects over SSH as the user that will run the services, and that user needs `sudo`.

```sh
ansible-galaxy collection install -r ansible/requirements.yml
cp ansible/inventory.ini.example ansible/inventory.ini
# Edit the inventory, then put your settings in ansible/host_vars/streamer.yml.
ansible-playbook -i ansible/inventory.ini ansible/install.yml
```

Add `-K` if `sudo` asks for a password. Example settings:

```yaml
capture_mqtt_host: homeassistant.local
capture_mqtt_user: your-user
capture_mqtt_password: "{{ lookup('env', 'MQTT_PASS') }}"
capture_env:
  AUDIO_DEVICE: Scarlett 6i6 USB
  AUDIO_CAPTURE_CHANNELS: 6
  AUDIO_CHANNEL_MAP: "3,4"
  AUDIO_MQTT_TOPIC_PREFIX: streamer

# Optional: copy finished recordings to another machine
capture_archive_host: archive.example.com
capture_archive_user: archiver
capture_archive_destination: /srv/archive/recordings
capture_archive_host_key: ssh-ed25519 AAAA...
```

With `capture_archive_host_key`, the playbook prints a public key to add to `authorized_keys` on the archive machine. If Ansible manages that machine too, set `capture_archive_inventory_host` instead and the role does this for you. The other options are described in the defaults of the [`capture`](../ansible/roles/capture/defaults/main.yml) and [`capture_archive`](../ansible/roles/capture_archive/defaults/main.yml) roles.

The playbook stops without changing anything if a recording is in progress.

## Settings

All settings are environment variables. The roles write them to `.capture.env` and `.recording-archive.env`. To run the code without Ansible, start from [`capture/.env.example`](../capture/.env.example).

| Variable | Default | Meaning |
| --- | --- | --- |
| `MQTT_HOST` | `homeassistant.local` | MQTT broker |
| `MQTT_PORT` | `1883` | MQTT broker port |
| `MQTT_USER`, `MQTT_PASS` | none | MQTT login, if the broker needs one |
| `AUDIO_DEVICE` | `plughw:CARD=CODEC,DEV=0` | ALSA name, or part of the device's name |
| `AUDIO_CAPTURE_CHANNELS` | `2` | Channels to open on the interface |
| `AUDIO_CHANNEL_MAP` | `1,2` | Inputs to use as left and right, counting from 1. A Scarlett 6i6 using inputs 3 and 4 needs `6` channels and `3,4` here. |
| `AUDIO_MQTT_TOPIC_PREFIX` | `aswitch` | Start of every topic, and the MQTT client name. Must be different on each streamer. |
| `AUDIO_ACTIVITY_ACTIVE_HOLD_SECONDS` | `2` | Sound needed before reporting `active` |
| `AUDIO_ACTIVITY_INACTIVE_HOLD_SECONDS` | `300` | Quiet needed before reporting `inactive` |
| `RECORDINGS_DIR` | `./recordings` | Where recordings are saved |
| `RECORDING_ATTENUATION_DB` | `0.0` | Gain applied to recordings only, such as `-6.0` |
| `GROOVENET_INGEST_ENABLED` | `false` | Turns on Groovenet uploads |
| `GROOVENET_INGEST_URL` | none | Required when uploads are on |
| `GROOVENET_SOURCE_ID` | `aswitch` | Name sent with each upload |
| `GROOVENET_SAMPLE_RATE` | `44100` | Capture rate while uploads are on. Otherwise the interface's default rate is used. |
| `GROOVENET_CHUNK_SECONDS` | `15` | Window length, 10 to 60 |
| `GROOVENET_SPOOL_DIR` | `./groovenet-spool` | Windows waiting to upload |
| `GROOVENET_INGEST_ONLY_WHEN_ACTIVE` | `false` | Uploads only while sound is detected |
| `GROOVENET_HTTP_TIMEOUT_SECONDS` | `30` | Upload timeout |
| `GROOVENET_RETRY_MIN_SECONDS`, `GROOVENET_RETRY_MAX_SECONDS` | `2`, `300` | Wait between retries |
| `GROOVENET_MAX_UNRECOGNIZED_ATTEMPTS` | `10` | Unknown rejections before a window is moved to `rejected/` |
| `AUDIO_LIVE_HOST`, `AUDIO_LIVE_TOKEN` | none | Both are needed to turn on live forwarding |
| `AUDIO_LIVE_PORT` | `8097` | Live receiver port |
| `RECORDING_ARCHIVE_HOST`, `_USER`, `_DESTINATION` | none | SSH destination. The path must be absolute, with no spaces. |
| `RECORDING_ARCHIVE_IDENTITY`, `_KNOWN_HOSTS` | none | SSH key and pinned host key files |
| `RECORDING_ARCHIVE_RETENTION_DAYS` | `7` | How long the local copy is kept after a successful transfer |

## MQTT topics

Each topic starts with `AUDIO_MQTT_TOPIC_PREFIX`.

| Topic | Payload | Retained |
| --- | --- | --- |
| `audio_activity/state` | `active`, `inactive` | yes |
| `audio_activity/rms` | level from 0 to 1 | no |
| `audio_recording/set` | command: `on`, `off` | |
| `audio_recording/state` | `on`, `off` | yes |
| `audio_recording/file` | path of the open recording | yes |
| `audio_recording/error` | message | no |
| `audio_recording/archive` | JSON with `state` (`transferring`, `ready` or `error`), `path` and `error` | yes |
| `audio_live/set` | command: `on`, `off`. Send it without the retain flag, or it is ignored. | |
| `audio_live/status` | `off`, `connecting`, `streaming` | yes |
| `audio_live/availability` | `online`, `offline` | yes |

## Recordings

Recordings are 16-bit stereo WAV files named `audio-YYYYMMDD-HHMMSS-microseconds.wav`. A file ends in `.wav.part` until it closes successfully. If recording fails or the power is cut, the `.part` file stays on the Pi for manual recovery and is not archived.

`recording_archive.py` copies finished files with `rsync` and records each success in `.archive-state.json` in the recordings folder. A local copy is deleted only after a recorded transfer to the current destination is older than the retention period. Deleting the state file makes the remaining recordings transfer again.
