# Wizard connection
<!-- agent-hint
covers: The data that a run with --track sends and receives: progress events, Home Assistant details and error report links.
source: lib/callback.sh, lib/ansible_progress.py, lib/homeassistant.sh, lib/launcher.sh.in
generated: no
verify: python3 docs/check_examples.py
see: command.md, install-run.md
-->

This page tells you what the launcher exchanges with the wizard. All of it needs the `--track TOKEN` argument. Without that argument, the launcher contacts no wizard API.

## Progress events

The launcher posts each event to `https://start-api.smartgic.io/v1/events` with the token in the `Authorization` header. A request holds the event name. A `failed` request can also hold a report link.

| Event | When the launcher sends it |
| --- | --- |
| `started` | The checks passed. |
| `downloading` | The download of the installer starts. |
| `installing` | `setup.sh` starts. |
| `installed` | `setup.sh` returned success. The setup check sends it again. |
| `services_ready` | All expected services run. |
| `audio_checking` | The speaker test starts. |
| `audio_passed` | You heard the test sentence. |
| `audio_failed` | The script could not reach OVOS, or you did not hear the sentence. |
| `microphone_checking` | The voice question starts. |
| `microphone_passed` | You confirmed a correct answer. |
| `microphone_failed` | You reported no correct answer. |
| `voice_ready` | You confirmed a correct answer. |
| `needs_attention` | The setup check ended without that answer. |
| `failed` | The installation ended with an error. |
| `cancelled` | A signal or `:cancel` stopped the installation. |

A code that the script rejects sends no event. A held lock sends no event. A failed [device check](command.md#checks-before-a-change), such as a missing `git`, sends only `failed`.

During `setup.sh`, an Ansible callback plugin sends more events. It reads task names, not the terminal output.

| Event | The installer work that starts it |
| --- | --- |
| `stage_system` | The first successful task of a system role, such as `ovos_config` |
| `stage_packages` | The first successful task of `ovos_virtualenv`, `ovos_containers` or `ovos_python` |
| `stage_services` | The first successful task of `ovos_services` |
| `stage_finalize` | The first successful task of `ovos_finalize` |
| `packages_installed` | `Copy Python requirements.txt files` or `Start docker service` succeeds |
| `audio_configured` | `Resolve ALSA default backend for .asoundrc` succeeds, then a task of `ovos_timezone` |
| `components_installed` | `Install Open Voice OS in Python venv` or `Deploy docker-compose stack` succeeds |

A `stage_` event shows that work started, not that it succeeded. An installer that renames a task sends less detail.

An event is best effort. Each request has a limit of 3 seconds, and a failed request does not stop the installation. The terminal shows the true state. A missing `curl` sends no event.

To stop the events from the setup check, remove `~/.config/ovos-installer/status-token`.

## Home Assistant handoff

A code with the `homeassistant` choice holds no address and no token. With `--track`, the launcher posts `{}` to `https://start-api.smartgic.io/v1/homeassistant` before it asks you.

| Response | Result |
| --- | --- |
| `200` with two lines: address and token | The installer gets both values. You see no Home Assistant question. |
| `204` with no body | The launcher asks you in the terminal. |
| Each other result | The installation stops. Enter the details again in the wizard and copy another command. |

The launcher accepts an address of at most 2048 characters with no query and no fragment. It accepts a token of 20 to 2048 characters from `A-Z`, `a-z`, `0-9`, `.`, `_`, `~` and `-`. The response has a limit of 4098 bytes. The launcher writes it to a temporary file that only its owner can read, and then removes the file.

## Error report

When a tracked installation fails, `ovos-installer` can upload a redacted log to `paste.uoi.io`. It does this without a question. The launcher sets `OVOS_INSTALLER_AUTO_REPORT=1` and `OVOS_INSTALLER_REPORT_FD=3` to permit it. A run without `--track` gets neither variable.

The installer writes only the link to descriptor 3. The launcher accepts only one `https://paste.uoi.io/` link of this run and adds it to the `failed` event. It does not send the log to the wizard API.

---
[← Prev](check-setup.md) · [Home](index.md) · [Next →](development.md)
