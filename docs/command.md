# Command line
<!-- agent-hint
covers: The arguments of v2.sh, the read-only modes, the preflight checks, the exit status and the message languages.
source: lib/launcher.sh.in, locales/messages.json
generated: no
verify: python3 docs/check_examples.py
see: install-run.md, setup-code.md
-->

This page is the reference for the command line of `v2.sh`. It also tells you which checks run before the script changes anything.

## Forms

```sh
sh v2.sh CODE
sh v2.sh CODE --track TOKEN
sh v2.sh --decode CODE
sh v2.sh --scenario CODE
```

| Argument | Meaning |
| --- | --- |
| `CODE` | A [setup code](setup-code.md): 16 characters, with or without the three hyphens. Lower case is accepted. |
| `--track TOKEN` | Sends progress to the wizard. `TOKEN` is 64 lower-case hexadecimal characters. See [Wizard connection](wizard-connection.md). |
| `--decode` | Prints the choices in the code as one line of JSON. |
| `--scenario` | Prints the installer scenario for the code as YAML. |

`--decode` and `--scenario` must be the first argument. They check the code and its age. They write no file, fetch no installer and send no event.

The script has no `--help` option.

## Checks before a change

The script stops at the first check that fails. All modes run these checks:

1. The operating system is 64-bit (`getconf LONG_BIT`).
2. The arguments have one of the forms above.
3. The code has 16 valid characters and a correct checksum.
4. The code has version 2, and the device clock shows that it is less than one hour old.
5. The choices in the code [fit together](setup-code.md#allowed-choices).

An installation then runs these checks:

1. The user is not root.
2. A Mac code runs on macOS. All other codes run on Linux.
3. `git` and `sudo` are installed.
4. `HOME` is an absolute path to a directory.
5. `~/ovos-installer` does not exist.
6. `~/.config` and `~/.config/ovos-installer` are directories and not links, when they exist.
7. `scenario.yaml`, `check-setup.sh`, `status-token` and `status-installed` are regular files, when they exist.
8. No other launcher holds `~/.config/ovos-installer/.launcher-lock`.

After a power loss, the lock folder can stay. Make sure that no launcher and no installer runs. Then remove the folder and copy another command from the wizard.

## Exit status

| Status | Meaning |
| --- | --- |
| `0` | `ovos-installer` returned success, or a read-only mode printed its result. |
| `1` | A check failed, the download failed, a necessary input was not available, or `ovos-installer` failed. |
| `129`, `130`, `143` | The run got a hangup, a Ctrl+C or `:cancel`, or a termination signal. |
| Other | Another exit status of `ovos-installer`. |

Status `0` does not mean that voice works. Run the [setup check](check-setup.md).

## Message languages

Before the script reads the code, it takes the language from `LC_ALL`, `LC_MESSAGES` or `LANG`. After the checksum passes, it takes the language of the code. The default is English.

| Language | Launcher messages | Environment prefix |
| --- | --- | --- |
| `pt-PT` | `pt-pt` | `pt` |
| `pt-BR` | Not supported. A `pt` environment gets `pt-pt`. | |
| `es-CO` | Not supported. An `es` environment gets `es-es`. | |
| `fr-FR` | `fr-fr` | `fr` |
| `it-IT` | `it-it` | `it` |
| `de-DE` | `de-de` | `de` |
| `nl-NL` | `nl-nl` | `nl` |
| `da-DK` | Not supported | |
| `kab` | `kab-dz` | `kab` |
| `hi-IN` | `hi-in` | `hi` |
| `bn-IN` | Not supported | |
| `mwr` | Not supported | |
| `ca-ES` | `ca-es` | `ca` |
| `en-US` | `en-us` | Each other value |
| `es-ES` | `es-es` | `es` |
| `eu-ES` | `eu-es` | `eu` |
| `gl-ES` | `gl-es` | `gl` |

In English, a rejected code gets a specific message. In the other languages, the script uses the messages for a 32-bit system, an expired code, a future date and a clock error. Each other rejection gets one "invalid code" message.

The messages are in [`locales/messages.json`](../locales/messages.json).

---
[Home](index.md) · [Next →](install-run.md)
