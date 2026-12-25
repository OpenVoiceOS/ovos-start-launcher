# Setup check
<!-- agent-hint
covers: The check-setup.sh script, its service checks, its speaker and microphone questions and its exit status.
source: lib/runtime.sh, lib/launcher.sh.in, locales/messages.json
generated: no
verify: python3 docs/check_examples.py
see: install-run.md, wizard-connection.md
-->

The launcher writes a check script on your device. Use it after an installation or a restart. It does not install anything.

```sh
sh "$HOME/.config/ovos-installer/check-setup.sh"
```

## Services

| Setup | Services that must run |
| --- | --- |
| All setups | `ovos-messagebus`, `ovos-core` |
| Server experience | `hivemind-listener` |
| Other experiences | `ovos-audio`, `ovos-listener` |

The script reads the state with the tool of your setup:

- Containers: `docker ps` for the Compose project `ovos`.
- Mac: `launchctl print` for each service.
- Other: `systemctl`, first for your user and then for the system.

It reports that the services run, that some do not run yet, or that it cannot check them. Running services do not show that your speaker or microphone works.

A server setup ends here. Test the speaker and the microphone on a satellite that connects to it.

## Speaker and microphone

The script needs a terminal for the questions.

1. Enter `1` to start the tests, or `2` to check the services again. Press Enter to stop.
2. The script sends a `speak` message with a test sentence on the OVOS message bus. When it cannot reach OVOS, it stops here.
3. Say if you heard it: `1` yes, `2` try again, `3` no.
4. With the default skills, say this to your device: "Hey Mycroft, what time is it?" Without them, say a command of a skill that you installed.
5. Say if OVOS gave a correct answer: `1` yes, `2` try again, `3` no.

The script does not listen to your microphone. Your answer is the result. Use your own wake word if you changed it.

The speaker test uses `ovos_bus_client` from `~/.venvs/ovos`. A container setup runs it in the `ovos_audio` container.

The sentence in your language is the `voicePhrase` entry of [`locales/messages.json`](../locales/messages.json).

## Container setups

The script runs the `docker` command as your user, without `sudo`. When your user cannot run `docker ps`, the script cannot check the services. When your user cannot run `docker exec`, the speaker test fails and the check stops. The script does not call `podman`, so a podman setup needs a `docker` command for these checks.

## Exit status

| Status | Meaning |
| --- | --- |
| `0` | You confirmed a correct spoken answer. |
| `3` | The check is not complete, a test failed, or it is a server setup. |
| `129`, `130`, `143` | A signal stopped the check. |

---
[← Prev](setup-code.md) · [Home](index.md) · [Next →](wizard-connection.md)
