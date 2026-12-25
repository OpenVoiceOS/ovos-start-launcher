#!/usr/bin/env python3
"""Compare the tables and the codec example in docs/ with the source files."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAILED = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def table(page, header):
    """Rows of the table whose header line starts with `| header |`."""
    lines = read(page).split(f"\n| {header} |", 1)[1].splitlines()[2:]
    rows = []
    for line in lines:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def names(cell):
    return re.findall(r"`([^`]+)`", cell)


def same(label, docs, source):
    print(f"{label}: {len(docs)} compared")
    if docs != source:
        FAILED.append(f"{label}\n  docs:   {docs}\n  source: {source}")


def found(label, docs, source):
    """Each item that the docs name is in the source text."""
    print(f"{label}: {len(docs)} compared")
    missing = [item for item in docs if item not in source]
    if missing or not docs:
        FAILED.append(f"{label}\n  not in the source: {missing}")


launcher = read("lib/launcher.sh.in")
runtime = read("lib/runtime.sh")
callback = read("lib/callback.sh")
contract = json.loads(read("contract.json"))

# Message languages and environment prefixes
prefixes = dict((locale, prefix) for prefix, locale in re.findall(r"(\w+)\*\) ovos_locale=([a-z-]+);;", launcher))
rows = table("docs/command.md", "Language")
same("launcher messages",
     sorted((names(r[1])[0], (names(r[2]) or [None])[0]) for r in rows if not r[1].startswith("Not supported")),
     sorted((loc, prefixes.get(loc)) for loc in json.loads(read("locales/messages.json"))))

# Scenario keys
body = launcher.split("\nscenario() {", 1)[1].split("\n}\n", 1)[0]
keys = re.findall(r"""["'] *([a-z_]+):""", body)
same("scenario keys", sorted(names(r[0])[0] for r in table("docs/install-run.md", "Key")), sorted(set(keys) - {"features"}))

# Installer variables and their fixed values
rows = table("docs/install-run.md", "Variable")
exported = set(re.findall(r"\b(LLM_[A-Z_]+|HOMEASSISTANT_[A-Z_]+|RUN_AS(?:_HOME)?|LOCALE)=", launcher))
same("installer variables", sorted(names(r[0])[0] for r in rows), sorted(exported))
same("fixed LLM values",
     sorted((names(r[0])[0], names(r[1])[0]) for r in rows if names(r[1]) and r[0].startswith("`LLM_")),
     sorted(re.findall(r"(LLM_(?:MAX_TOKENS|TEMPERATURE|TOP_P))=([0-9.]+)", launcher)))

# Setup code layout and fields
same("code layout", [(names(r[0])[0], int(r[1])) for r in table("docs/setup-code.md", "Part")],
     [(p["name"], p["width"]) for p in contract["layout"]])
same("code fields", [(names(r[0])[0], int(r[1])) for r in table("docs/setup-code.md", "Field")],
     [(f["name"], f["width"]) for f in contract["fields"]])

# Codec exports
same("codec exports", sorted(re.match(r"`(\w+)", r[0]).group(1) for r in table("docs/setup-code.md", "Export")),
     sorted(re.findall(r"^export (?:const|function) (\w+)", read("codec.mjs"), re.M)))

# Codec example: encode it from contract.json and compare with the printed code
example = read("docs/setup-code.md").split("encodeRecipeCode({", 1)[1]
fields, rest = example.split("}", 1)
state = {k: {"true": True, "false": False}.get(v, v.strip("'"))
         for k, v in re.findall(r"(\w+): ('[^']*'|true|false)", fields)}
issued = int(re.search(r"issuedAt: (\d+)", rest).group(1))
payload = sum(f["values"].index(state[f["name"]]) << f["offset"] for f in contract["fields"])
word = ((contract["version"] << 28 | payload) << 40 | issued).to_bytes(9, "big")
crc = 0
for byte in word:
    crc ^= byte
    for _ in range(8):
        crc = ((crc << 1) ^ (7 if crc & 128 else 0)) & 255
wire = int.from_bytes(word + bytes([crc]), "big")
code = "".join(contract["alphabet"][(wire >> shift) & 31] for shift in range(75, -1, -5))
same("codec example", re.search(r"// '([^']+)'", rest).group(1),
     "-".join(code[i:i + 4] for i in range(0, 16, 4)))

# Services of the setup check
base = re.search(r"ovos_services='([^']+)'", runtime).group(1).split()
server, other = [s.split() for s in re.findall(r'ovos_services="\$ovos_services ([^"]+)"', runtime)]
same("services", [names(r[1]) for r in table("docs/check-setup.md", "Setup")], [base, server, other])

# Progress events
tables = read("docs/wizard-connection.md").split("\n| Event |")
events = [[names(line.split("|")[1])[0] for line in part.splitlines()[2:] if line.startswith("|")]
          for part in (tables[1].split("\n\n")[0], tables[2].split("\n\n")[0])]
allowed = re.search(r'case "\$1" in (started\|[a-z_|]+)\)', callback).group(1).split("|")
same("shell events", events[0], allowed)
plugin = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(read("lib/ansible_progress.py")).body
          if isinstance(n, ast.Assign) and n.targets[0].id in ("EVENTS", "COMPLETED", "CHECKPOINTS")}
same("plugin events", events[1], list(plugin["EVENTS"][1:] + plugin["COMPLETED"]))
docs_tasks = {names(r[0])[0]: sorted(n for n in names(r[1]) if " " in n)
              for r in table("docs/wizard-connection.md", "Event | The installer work that starts it")
              if names(r[0])[0] in ("packages_installed", "components_installed")}
source_tasks = {e: sorted(k[2] for k, v in plugin["CHECKPOINTS"].items() if v == e) for e in plugin["CHECKPOINTS"].values()}
same("checkpoint tasks", docs_tasks, source_tasks)

# Script options and device paths that the README and the pages name
pages = [read("README.md")] + [p.read_text(encoding="utf-8") for p in sorted((ROOT / "docs").glob("*.md"))]
options = sorted({o for text in pages for o in re.findall(r"v2\.sh(?: CODE)? (--[a-z]+)", text)})
found("options", options, set(re.findall(r"--[a-z]+", launcher)))
paths = sorted({p for text in pages for p in re.findall(r"\$HOME/(\.config/[\w./-]+)", text)})
found("device paths", [f"$HOME/{p}" for p in paths], launcher + runtime)

# The index lists each page
linked = re.findall(r"^\| \[[^\]]+\]\(([\w-]+\.md)\)", read("docs/index.md"), re.M)
same("index pages", sorted(linked), sorted(p.name for p in (ROOT / "docs").glob("*.md") if p.name != "index.md"))

# Test commands are the commands of the workflow
workflow = read(".github/workflows/pages.yml")
for page in ("docs/development.md", "AGENTS.md"):
    commands = re.findall(r"^(?:node|sh|bash|shellcheck) .+$", read(page), re.M)
    commands = [c for c in commands if not c.startswith("sh v2.sh")]
    found(f"{page} commands", commands, workflow)

for failure in FAILED:
    print("DIFFERENT:", failure)
sys.exit(1 if FAILED else 0)
