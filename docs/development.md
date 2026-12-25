# Development
<!-- agent-hint
covers: The source files, how to build v2.sh, how to run the tests and how GitHub publishes the launcher.
source: scripts/build-launcher.py, .github/workflows/pages.yml, package.json, test/
generated: no
verify: python3 docs/check_examples.py
see: command.md, ../AGENTS.md
-->

This page is for those who change the launcher. `v2.sh` is a generated file: edit its sources and build it again.

## Source files

| File | Content |
| --- | --- |
| [`lib/launcher.sh.in`](../lib/launcher.sh.in) | Template: code decoding, checks, download, `sudo` step and cleanup |
| [`lib/runtime.sh`](../lib/runtime.sh) | Terminal input and the setup check |
| [`lib/callback.sh`](../lib/callback.sh) | Progress events and saved token |
| [`lib/homeassistant.sh`](../lib/homeassistant.sh) | Home Assistant handoff |
| [`lib/ansible_progress.py`](../lib/ansible_progress.py) | Ansible callback plugin |
| [`lib/scenario_cleanup.py`](../lib/scenario_cleanup.py) | Removal of the scenario file of a run |
| [`locales/messages.json`](../locales/messages.json) | Terminal messages |
| [`codec.mjs`](../codec.mjs) | JavaScript codec for the setup code |
| [`contract.json`](../contract.json) | Code format, field values and test vectors |
| [`index.html`](../index.html) | Landing page of the published files |
| [`v2.sh`](../v2.sh) | The generated launcher |

## Build

```sh
python3 scripts/build-launcher.py
```

`npm run build` runs the same script. The script puts the sources and all messages into `v2.sh`. It removes most comment lines. It stops when a language misses a message key.

The launcher runs as one `sh -c` argument, so its size has a limit. A test keeps `v2.sh` smaller than 124 KiB.

## Tests

The tests need Node, Git, Python with `pytest`, and `ansible-core` 2.17. The workflow uses Python 3.11.

```sh
uv venv --python 3.11
uv pip install --python .venv/bin/python pytest 'ansible-core>=2.17,<2.18'
node --test test/*.test.mjs
.venv/bin/python -m pytest test/ -q
sh -n v2.sh
bash --posix -n v2.sh
shellcheck -s sh -e SC1112 v2.sh lib/runtime.sh lib/callback.sh
```

The launcher tests replace `sudo`, `curl` and the installer with local fakes. They do not run the real installer.

## Publication

[`pages.yml`](../.github/workflows/pages.yml) runs the tests on Ubuntu and macOS for each pull request to `dev` and each push to `dev`. After a push to `dev`, it publishes `v2.sh` and `index.html` to GitHub Pages.

---
[← Prev](wizard-connection.md) · [Home](index.md)
