# Setup code
<!-- agent-hint
covers: The format and age limit of the setup code, the choices that it holds, the rules between choices and the codec.mjs API.
source: codec.mjs, contract.json, contract-v1.json, lib/launcher.sh.in
generated: no
verify: python3 docs/check_examples.py
see: command.md, install-run.md
-->

A setup code holds your choices and the time when the wizard made it. This page is for those who read the code format or write a program that makes codes.

## Format

A code has 16 Crockford Base32 characters in four groups: `XXXX-XXXX-XXXX-XXXX`. The alphabet is `0123456789ABCDEFGHJKMNPQRSTVWXYZ`. It has no `I`, `L`, `O` or `U`.

The 80 bits are big-endian:

| Part | Bits |
| --- | --- |
| `version` | 4 |
| `payload` | 28 |
| `issuedAt` | 40 |
| `checksum` | 8 |

`version` is `2`. `issuedAt` is a Unix time in seconds. `checksum` is CRC-8/SMBUS (polynomial `0x07`, start value `0`, no reflection) of the first nine bytes.

A code is valid when `0 < issuedAt <= now < issuedAt + 3600`. The launcher reads `now` from `date +%s` on the device. The limit stops a late start. It does not stop an installation that runs.

The checksum finds typing errors. It is not a signature, and nothing can revoke a code.

Version 1 codes have 8 characters and no time. The launcher rejects them.

## Choices

The `payload` holds 15 fields, from the most significant bit to the least significant bit. [`contract.json`](../contract.json) lists the values of each field and test vectors. To print the values, run this command:

```sh
jq -r '.fields[] | "\(.name): \(.values|join(", "))"' contract.json
```

| Field | Bits | What it controls |
| --- | --- | --- |
| `device` | 4 | Hardware and operating system target |
| `experience` | 2 | Installer profile |
| `locale` | 4 | Message and installer language |
| `method` | 1 | Python virtualenv or containers |
| `channel` | 1 | OVOS release channel |
| `expertise` | 2 | No effect on the installation |
| `speech` | 2 | Speech engine |
| `memory` | 2 | Rule check for local speech |
| `cpu` | 2 | Rule check for local speech |
| `piModel` | 2 | Rule check for local speech |
| `llmMode` | 2 | Language model connection |
| `extraSkills` | 1 | Extra skills |
| `telemetry` | 1 | Installation statistics |
| `skills` | 1 | Default skills |
| `homeassistant` | 1 | Home Assistant connection |

## Allowed choices

The launcher rejects these combinations. The "server experience" is the value of `experience` that selects the `server` profile.

- The `server` device needs the server experience.
- The `mark1`, `mark2` and `devkit` devices cannot use the server experience.
- The `mark2`, `devkit` and `mac` devices need `method` `virtualenv` and `channel` `alpha`.
- The `mark1` and `windows` devices need `method` `virtualenv`.
- `extraSkills` needs `skills`.
- The server experience needs `speech` `auto`, `homeassistant` off and `llmMode` `off`.
- The server experience with `containers` cannot use `extraSkills`.

`speech` `local` also has these rules:

- `method` is `virtualenv`, `channel` is `alpha` and `memory` is `8plus`.
- `cpu` is `arm64` or `avx2`.
- `locale` is not `hi-in` or `kab-dz`.
- The device is not `mark1`, `mark2` or `devkit`.
- A `pi` device needs `piModel` `pi5` and `cpu` `arm64`.
- A `jetson` or `mac` device needs `cpu` `arm64`.

## JavaScript codec

[`codec.mjs`](../codec.mjs) is an ES module. Import it from a copy of this repository. It does not apply the rules in [Allowed choices](#allowed-choices).

| Export | What it does |
| --- | --- |
| `encodeRecipeCode(state, {issuedAt})` | Returns a grouped code. `state` has the 15 fields and no other key. `issuedAt` defaults to the clock. |
| `decodeRecipeCode(input, {now, allowLegacy, allowExpired})` | Returns the fields of a code. |
| `decodeRecipeEnvelope(input, {now, allowLegacy, allowExpired})` | Returns `{version, issuedAt, expiresAt, state}`. |
| `COMPACT_VERSION` | `2` |
| `COMPACT_ALPHABET` | The 32 characters |
| `COMPACT_FIELDS` | The frozen field list |
| `RECIPE_TTL_SECONDS` | `3600` |
| `MAX_RECIPE_TIMESTAMP` | `1099511627775` |

A bad input throws `TypeError` or `RangeError`. `allowLegacy` reads version 1 codes, and `allowExpired` reads expired codes. Use them only to get the choices back. They do not skip the checksum or a future date. [`contract-v1.json`](../contract-v1.json) describes version 1.

This call gives the `computer-default` vector of `contract.json`:

```js
import { encodeRecipeCode } from './codec.mjs';

encodeRecipeCode({
  device: 'computer', experience: 'ready', locale: 'en-us', method: 'virtualenv',
  channel: 'testing', expertise: 'guided', speech: 'auto', memory: 'unknown',
  cpu: 'unknown', piModel: 'unknown', llmMode: 'off', extraSkills: false,
  telemetry: false, skills: true, homeassistant: false,
}, { issuedAt: 1700000000 }); // '4400-00G0-CN9Z-2055'
```

---
[← Prev](install-run.md) · [Home](index.md) · [Next →](check-setup.md)
