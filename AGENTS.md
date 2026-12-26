# Working on this repository

This repository is public. Keep addresses, hostnames, room names, account names, secret references and real capture filenames out of code, tests, docs and commit messages. Use `192.0.2.x` addresses and `.example.com` or `.test` names in examples. Settings for a particular home belong in the repository that deploys it.

## Capture rules

- Only `audio_activity.py` opens the audio interface. Add new uses of the audio to its shared stream, not as a second process.
- Never do network I/O on the capture thread. Queue the audio, and drop it if the queue is full.
- Live audio is never replayed after a reconnect. Ignore retained live commands, and start with forwarding off.
- Hold `state_lock` when touching `RecordingWriter` state from another thread.
- An open recording ends in `.wav.part`. Rename it to `.wav` only after it closes successfully.
- Never delete a recording without a matching receipt in `.archive-state.json`. Retention counts from the transfer, not from the recording.
- The Groovenet window filename holds the timestamp, session and sequence that the server uses to spot duplicates. Do not change its format.
- When audio goes inactive, discard the partial Groovenet window so that two sessions are never joined.

## Compatibility

Installed systems depend on MQTT topics, environment variable names, module filenames and the `audio_activity` and `recording-archive` unit names. Changing one, or changing its default, is a breaking change.

## Conventions

- Roles take plain variables. They do not read secrets managers or name inventory groups.
- Settings come from environment variables. Document each one in `docs/capture.md`.
- Use `logging`, not `print()`, and pass values as arguments instead of f-strings.
- Set MQTT credentials only when a username is configured.
