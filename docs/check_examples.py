#!/usr/bin/env python3
"""Compare the README and docs/ with the source. Reads files only; standard library."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]
NOT_RUN = {
    "uv pip install": "needs the network and installs the package",
    "README python example": "imports NeMo and downloads a model; compared with test/test_transcribe.py",
}
errors = []


def check(what, got, want):
    if got != want:
        errors.append(f"{what}: page has {got!r}, source has {want!r}")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(text, header):
    """Cells of the table that starts with the given header line, without backticks."""
    body = text.split(header, 1)[1].lstrip("\n").splitlines()[1:]
    out = []
    for line in body:
        if not line.startswith("|"):
            break
        out.append([c.strip().replace("`", "") for c in line.strip("|").split("|")])
    return out


source = read("ovos_stt_plugin_nemo/__init__.py")
tree = ast.parse(source)
tables = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
          if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("LANG2MODEL", "MODEL2URL")}
lang2model, model2url = tables["LANG2MODEL"], tables["MODEL2URL"]
engine = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "NemoSTT")
methods = {n.name for n in engine.body if isinstance(n, ast.FunctionDef)}

pyproject = tomllib.loads(read("pyproject.toml"))
package = pyproject["project"]["name"]
entry, target = next(iter(pyproject["project"]["entry-points"]["opm.stt"].items()))

# configuration keys: every self.config.get() call, plus lang from the base class
keys = {}
for node in ast.walk(engine):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        keys[node.args[0].value] = node.args[1].value if len(node.args) > 1 else None
if "self.lang" in source:
    keys["lang"] = None

readme, models, python = read("README.md"), read("docs/models.md"), read("docs/python.md")
key_rows = rows(readme, "| Key | Default | Effect |")
check("README config keys", sorted(r[0] for r in key_rows), sorted(keys))
for key, default, _ in key_rows:
    if keys.get(key) is not None:
        check(f"default of {key}", default, str(keys[key]))
    elif key == "use_cuda":
        check("default of use_cuda", default, "false")

# json blocks
blocks = 0
for name, text in (("README.md", readme), ("docs/models.md", models)):
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        blocks += 1
        stt = json.loads(block)["stt"]
        check(f"{name} module", stt["module"], entry)
        for key, value in stt.get(entry, {}).items():
            check(f"{name} key {key} exists", key in keys, True)
            if key == "model":
                check(f"{name} model {value} is known", value in model2url, True)

# default model table
table = rows(models, "| Language tag | Code | Default model |")
check("leader order", [r[0] for r in table[:len(LEADERS)]], LEADERS)
others = [r[0] for r in table[len(LEADERS):]]
check("other rows in code order", others, sorted(others))
for tag, code, model in table:
    check(f"code of {tag}", code, tag.split("-")[0])
    check(f"default model of {tag}", model, lang2model.get(code, "not supported"))
check("languages in the table", sorted({r[1] for r in table if r[2] != "not supported"}), sorted(lang2model))

# publishers of the address table
orgs = {url.split("/")[3] for url in model2url.values()}
check("publishers", sorted(re.findall(r"^- \[?([\w-]+)", models.split("these publishers:")[1], re.M)), sorted(orgs))
neon = sorted(name.split("_")[1] for name, url in model2url.items() if "/neongeckocom/" in url)
for name, text, start in (("README.md", readme, "provides [models]"), ("docs/models.md", models, "[neongeckocom]")):
    line = next(l for l in text.splitlines() if start in l)
    check(f"{name} NeonGeckoCom languages", sorted(re.findall(r"`(\w+)`", line)), neon)
check("aina name", "stt-ca-citrinet-512" in model2url, True)

# the sed command of models.md must match the source
check("sed anchor", bool(re.search(r"^MODEL2URL = \{.*?^\}", source, re.S | re.M)), True)
check("sed command", "sed -n '/^MODEL2URL = {/,/^}/p' ovos_stt_plugin_nemo/__init__.py" in models, True)
check("download folder", "/nemo_stt_models" in source and "nemo_stt_models" in models, True)

# members and messages


def signature(function):
    """The arguments as a page writes them: names and defaults, without self and annotations."""
    names = [a.arg for a in function.args.args]
    defaults = [None] * (len(names) - len(function.args.defaults)) + [ast.unparse(d) for d in function.args.defaults]
    return ", ".join(n if d is None else f"{n}={d}" for n, d in zip(names, defaults) if n not in ("self", "cls"))


signatures = {n.name: signature(n) for n in engine.body if isinstance(n, ast.FunctionDef)}
for member, _ in rows(python, "| Member | Result |"):
    name, _, args = member.partition("(")
    if name == "transcribe":  # the base class in ovos-plugin-manager defines it
        continue
    check(f"member {name} exists", name in methods, True)
    if args:
        check(f"arguments of {name}", args.rstrip(")"), signatures.get(name))
messages = []
for node in ast.walk(engine):
    if isinstance(node, ast.JoinedStr):
        messages.append("".join(v.value if isinstance(v, ast.Constant) else f"<{ast.unparse(v.value)}>"
                                for v in node.values))
    elif isinstance(node, ast.Constant) and isinstance(node.value, str):
        messages.append(node.value)
for error, _, message in rows(python, "| Error | When | Message |"):
    check(f"message of {error}", message.replace("`", "") in [m.replace("`", "") for m in messages], True)
    check(f"{error} is raised", f"raise {error}(" in source, True)
check("GPU warning", "'use_cuda' is set in config, but GPU is not available" in messages, True)

# install line and README example
check("install line", f"uv pip install --prerelease=allow {package}\n" in readme, True)
example = re.search(r"```python\n(.*?)```", readme, re.S).group(1)
compile(example, "README example", "exec")
check("example import", f"from {target.split(':')[0]} import {target.split(':')[1]}" in example, True)
fixture = re.search(r'AudioFile\("([^"]+)"\)', example).group(1)
check("fixture exists", (ROOT / fixture).is_file(), True)
output = re.search(r"Output:\n\n```text\n(.*?)\n```", readme, re.S).group(1)
check("example output is the test assertion", f'== "{output}"' in read("test/test_transcribe.py"), True)

print(f"compared: {len(key_rows)} config keys, {blocks} json blocks, {len(table)} language rows, "
      f"{len(lang2model)} default models, {len(model2url)} addresses, {len(orgs)} publishers")
for command, reason in NOT_RUN.items():
    print(f"NOT_RUN {command}: {reason}")
for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
