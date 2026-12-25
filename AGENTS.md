# ovos-start-launcher

The device-side shell launcher of OVOS Start. `v2.sh` checks a setup code and runs `ovos-installer` with its choices. The website and the progress API are in `OpenVoiceOS/ovos-start`.

## Map

| Path | Content |
| --- | --- |
| `lib/launcher.sh.in` | Launcher template |
| `lib/runtime.sh`, `lib/callback.sh`, `lib/homeassistant.sh` | Shell parts that the build embeds |
| `lib/ansible_progress.py`, `lib/scenario_cleanup.py` | Python that the build embeds |
| `locales/messages.json` | Terminal messages |
| `codec.mjs`, `contract.json`, `contract-v1.json` | Setup code format |
| `scripts/build-launcher.py` | Builds `v2.sh` |
| `v2.sh` | Generated file. Do not edit it. |
| `test/` | Node and pytest tests |
| `docs/` | Pages. Start at `docs/index.md`. |

## Commands

The CI file is `.github/workflows/pages.yml`.

```sh
python3 scripts/build-launcher.py
git diff --exit-code -- v2.sh
node --test test/*.test.mjs
uv venv --python 3.11
uv pip install --python .venv/bin/python pytest 'ansible-core>=2.17,<2.18'
.venv/bin/python -m pytest test/ -q
sh -n v2.sh
bash --posix -n v2.sh
shellcheck -s sh -e SC1112 v2.sh lib/runtime.sh lib/callback.sh
python3 docs/check_examples.py
```

`git diff` compares with the index. Stage `v2.sh` or commit it before that check. CI does not run `docs/check_examples.py`.

## Enforced rules

- `v2.sh` matches the build of its sources (CI and `test/test_launcher.py`).
- No `v1.sh` exists (CI and `test/test_launcher.py`).
- Each language has the same message keys, and no message is empty (`scripts/build-launcher.py`).
- There are 12 languages, and `v2.sh` is smaller than 124 KiB (`test/test_launcher.py`).
- `codec.mjs`, `contract.json` and `contract-v1.json` agree on the fields (`test/codec.test.mjs`).
- The payload uses 28 bits. The code vectors are frozen (`test/codec.test.mjs`, `test/test_launcher.py`).
- The launcher fetches only `refs/heads/main` of `ovos-installer` (`test/test_launcher.py`).
- Tests use fake `sudo`, `curl` and installer commands (`test/test_launcher.py`).
