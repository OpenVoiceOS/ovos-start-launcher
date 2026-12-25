# Installation run
<!-- agent-hint
covers: The steps of an installation, the scenario file, the prompts, the variables for the installer and the files on the device.
source: lib/launcher.sh.in, lib/runtime.sh, lib/homeassistant.sh, lib/scenario_cleanup.py
generated: no
verify: python3 docs/check_examples.py
see: command.md, wizard-connection.md
-->

This page tells you what `sh v2.sh CODE` does on your device after the [checks](command.md#checks-before-a-change) pass.

## Steps

1. The script creates `~/.config/ovos-installer` with mode `0700` and takes the lock.
2. It fetches `refs/heads/main` from `https://github.com/OpenVoiceOS/ovos-installer.git` into a temporary folder. It checks out that commit and verifies it. A failed fetch keeps your settings.
3. It copies an existing `scenario.yaml` to `scenario.yaml.backup.XXXXXX`.
4. It prints the command for the [setup check](check-setup.md).
5. It starts a second script with `sudo`.
6. That script looks for Bash 4 or later with the helper of the installer. It stops when it finds none.
7. It [asks for the service details](#prompts) that your choices need.
8. It moves an existing `~/.venvs/ovos-installer` to `~/.venvs/ovos-installer.backup.XXXXXX/runtime`.
9. It puts `scenario.yaml` and `check-setup.sh` in the configuration folder and runs `setup.sh`.
10. It removes the `scenario.yaml` that it wrote. The backup stays.
11. After a successful installation, it runs the setup check.

The script keeps the exit status of the installer. It does not try the installation again. When the installation fails, read the terminal and `/var/log/ovos-installer.log`.

## Scenario file

`ovos-installer` reads `~/.config/ovos-installer/scenario.yaml`. The script writes these keys from the [choices in the code](setup-code.md#choices):

| Key | Value |
| --- | --- |
| `uninstall` | `false` |
| `method` | The `method` choice |
| `channel` | The `channel` choice |
| `profile` | `server` for the server experience, else `ovos` |
| `speech_engine` | The `speech` choice. The key is absent for `auto`. |
| `hardware` | `mark2` or `devkit`. The key is absent for other devices. |
| `skills` | Under `features`: the `skills` choice |
| `extra_skills` | Under `features`: the `extraSkills` choice |
| `gui` | Under `features`: `true` for `mark2` and `devkit` |
| `homeassistant` | Under `features`: the `homeassistant` choice |
| `llm` | Under `features`: `true` when `llmMode` is not `off` |
| `raspberry_pi_tuning` | `true` for `pi`, `mark1`, `mark2` and `devkit` |
| `share_telemetry` | The `telemetry` choice |
| `share_usage_telemetry` | `false` |

To see the file for your code, run `sh v2.sh --scenario CODE`.

## Prompts

The script asks only for what your choices need. It reads the answers from the terminal.

| Choice | Questions |
| --- | --- |
| `homeassistant` | Home Assistant address and long-lived token, unless the [wizard sends them](wizard-connection.md#home-assistant-handoff) |
| `llmMode` `local` or `online` | Address of an OpenAI-compatible API, model name and API key |

An address starts with `http://` or `https://` and has a host. It has no space, `@`, `#` or backslash. The terminal does not show a token or a key. Type `:cancel` or press Ctrl+C to stop. The script then keeps your previous settings.

## Variables for the installer

| Variable | Value |
| --- | --- |
| `LOCALE` | The `locale` choice |
| `RUN_AS` | The user that ran `sudo` |
| `RUN_AS_HOME` | The home folder of that user |
| `HOMEASSISTANT_URL` | The Home Assistant address |
| `HOMEASSISTANT_API_KEY` | The Home Assistant token |
| `LLM_API_URL` | The API address |
| `LLM_MODEL` | The model name |
| `LLM_API_KEY` | The API key |
| `LLM_PERSONA` | A request for short spoken answers in your language |
| `LLM_MAX_TOKENS` | `300` |
| `LLM_TEMPERATURE` | `0.2` |
| `LLM_TOP_P` | `0.1` |

The `HOMEASSISTANT` variables are set only for the `homeassistant` choice. The `LLM` variables are set only for `llmMode` `local` or `online`. The script also clears the inherited Git variables, such as `GIT_DIR`, before the download.

## Files on the device

The paths are relative to your home folder.

| Path | Mode | After the run |
| --- | --- | --- |
| `.config/ovos-installer/scenario.yaml` | `0600` | Removed |
| `.config/ovos-installer/scenario.yaml.backup.XXXXXX` | `0600` | Stays |
| `.config/ovos-installer/check-setup.sh` | `0700` | Stays |
| `.config/ovos-installer/status-token` | `0600` | Stays. It holds the progress token, or an empty line. |
| `.config/ovos-installer/status-installed` | `0600` | Stays. It holds the token after a successful installation. |
| `.venvs/ovos-installer.backup.XXXXXX/` | `0700` | Stays. Each run that finds an installer virtualenv adds one. |

The removal of `scenario.yaml` needs Python 3. It runs as your user. It removes only the file that the run wrote, and it leaves a file that replaced it. The file can stay after a power loss, or when a run fails and no Python is installed.

---
[← Prev](command.md) · [Home](index.md) · [Next →](setup-code.md)
