# Extraction plan

This code comes from a larger repository that deploys one home's servers and streamers. That repository (the "deployment repository" below) keeps the device list, addresses, per-device settings, secrets, monitoring and deploy commands. This one gets the reusable streamer software.

## Layout

| Folder | Contents | State |
| --- | --- | --- |
| `capture/` | Capture, recording, archiving and upload code, with tests | here |
| `control/` | Preamp, amp, IR, DAC and source-switch services, with tests | planned |
| `display/` | OLED service | planned |
| `ansible/roles/` | Installation roles, with unit templates inside each role | `capture` and `capture_archive` are here |
| `esphome/`, `home_assistant/` | Example configurations | planned |
| `enclosure/` | Printable case | later |

The systemd units are templates because the user and folder differ between installations, so they live in the roles instead of a top-level `systemd/` folder.

## How the deployment repository will use this

1. It records a release tag of this repository and checks that tag out into an ignored folder before deploying.
2. Its Ansible `roles_path` includes `ansible/roles` from that checkout. A setting points at a local working copy instead, for testing unreleased changes.
3. Roles find their source files relative to `role_path`, so they work from any checkout.
4. Roles take plain variables. They do not read secrets managers or name inventory groups. The deployment repository looks up credentials, certificates and the archive host, then passes them in.

A Git checkout is used instead of an Ansible collection because a collection would need `roles/` at the top level, and some deployment playbooks also copy files from `capture/` directly.

## Steps

Each step is tested on one streamer before the other, and the deployment repository keeps its own copy until the replacement works.

1. **Capture and recording code** with tests and CI. Done.
2. **Capture and archive roles.** Written, and tested in containers but not on a Pi. Still to do: tag a release and switch the deployment repository to it. The archive role is called `capture_archive` so that it does not clash with the deployment repository's `recording_archive`. The new roles write `.capture.env` and leave the old shared `.env` alone, so the old roles can be restored by running them again.
3. **Control services**: preamp, amp, IR, DAC status and source switching, with their role, ESPHome and Home Assistant examples.
4. **Shairport Sync role**, including the DAC wake hook, the metadata bridge and their test.
5. **CamillaDSP role.**
6. **OLED service**, which is new. It does not depend on steps 3 to 5 and can come earlier.

The live-stream server stays in the deployment repository. Only its forwarder, `capture/live_audio.py`, is here.
