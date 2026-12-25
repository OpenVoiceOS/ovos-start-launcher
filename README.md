# OVOS Start launcher
<!-- agent-hint
covers: What the launcher does on the device, how to start it, what it needs and how to check the setup.
source: v2.sh, lib/launcher.sh.in, lib/runtime.sh, lib/callback.sh, locales/messages.json
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

The OVOS Start launcher is the shell script [`v2.sh`](v2.sh). It runs on the device where you install [OpenVoiceOS](https://github.com/OpenVoiceOS).

The script checks the setup code from the [OVOS Start wizard](https://start.openvoiceos.org/) and then runs [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) with your choices.

The website and the progress API are in [ovos-start](https://github.com/OpenVoiceOS/ovos-start).

## Start an installation

You do not install the launcher. The wizard gives you a command that runs it.

1. Open the [wizard](https://start.openvoiceos.org/) and choose your setup.
2. Prepare your device, then copy the install command.
3. Paste the command into the terminal of your device and follow the prompts.

The device needs these:

- A 64-bit operating system.
- Linux. A Mac setup needs macOS. A Windows setup runs in Ubuntu in WSL2.
- A normal user account with `sudo`. Do not run the command as root.
- `git` and `curl`.
- Bash 4 or later.
- No file or folder at `~/ovos-installer`.

Each installation uses the `main` branch of `ovos-installer`. A Mac with no OpenVoiceOS installation needs Apple Silicon and macOS 15 or later. `ovos-installer` applies this rule.

## Before you paste the command

- A setup code expires one hour after the wizard makes it. When it expires, copy another command from the wizard.
- Keep the command private. A wizard command can hold a token that reports the progress of your installation.
- With that token, a failed installation can upload a log to `paste.uoi.io`. `ovos-installer` redacts the known keys and does not ask you first.
- The setup code holds no address, password or key.

## Run the script yourself

In a copy of this repository, run this command:

```sh
sh v2.sh --scenario XXXX-XXXX-XXXX-XXXX
```

Replace `XXXX-XXXX-XXXX-XXXX` with a setup code that is less than one hour old. The script prints the installer scenario and changes nothing. See [Command line](docs/command.md).

## Check your setup

After an installation or a restart, run this command:

```sh
sh "$HOME/.config/ovos-installer/check-setup.sh"
```

It checks the services and helps you test your speaker and your microphone.

## Documentation

| Page | What you get there |
| --- | --- |
| [Command line](docs/command.md) | Arguments, modes, exit status and message languages |
| [Installation run](docs/install-run.md) | The steps, the scenario file, the prompts and the files on the device |
| [Setup code](docs/setup-code.md) | The code format, the allowed choices and the JavaScript codec |
| [Setup check](docs/check-setup.md) | The service, speaker and microphone checks |
| [Wizard connection](docs/wizard-connection.md) | Progress events, the Home Assistant handoff and error reports |
| [Development](docs/development.md) | Source files, build, tests and publication |
| [OVOS technical manual: ovos-installer](https://openvoiceos.github.io/beta-technical-manual/ovos-installer/) | The installer that the launcher starts, and the web wizard |

## Sponsorship

[![Sponsored by NLnet through the NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS/)

Supported by [NLnet](https://nlnet.nl/) through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund/), with European Commission funding for the [Next Generation Internet](https://ngi.eu/) programme ([grant 101135429](https://cordis.europa.eu/project/id/101135429)).

## License

Apache-2.0. See [LICENSE](LICENSE).
