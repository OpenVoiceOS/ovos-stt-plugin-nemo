# AGENTS.md

OpenVoiceOS speech-to-text plugin that transcribes with NVIDIA NeMo models. Entry point: group `opm.stt`, name `ovos-stt-plugin-nemo`, class `ovos_stt_plugin_nemo:NemoSTT`.

## Map

| Path | What it holds |
| :--- | :--- |
| `ovos_stt_plugin_nemo/__init__.py` | the whole plugin: `LANG2MODEL` (default models), `MODEL2URL` (address table), `NemoSTT` |
| `ovos_stt_plugin_nemo/version.py` | the version. Only the release workflows edit it |
| `pyproject.toml` | metadata, dependencies, entry point, `test` extra |
| `test/test_stt.py` | tables, signatures and the addresses of the default models |
| `test/test_transcribe.py` | loads real models and transcribes `test/fixtures/command.wav` |
| `docs/` | user pages and `check_examples.py` |

## Test and lint

`.github/workflows/build_tests.yml` installs the package with the `test` extra, with prereleases allowed, and runs `pytest test`. The workflow file lists the Python versions.

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test
```

The tests need internet access. `test/test_transcribe.py` downloads models.

`.github/workflows/lint.yml` runs ruff:

```bash
ruff check .
```

Check the docs against the source:

```bash
python3 docs/check_examples.py
```

## Rules that a test or a workflow enforces

- Each default model in `LANG2MODEL` has an address in `MODEL2URL` that answers with HTTP 200.
- Each address in `MODEL2URL` starts with `https://` and ends with `.nemo`.
- `available_languages` equals the keys of `LANG2MODEL`.
- `NemoSTT.download` is a static method, and `execute` has the arguments `audio` and `language`.
- The default English model transcribes the fixture as "what time is it in london".
- The default Chinese and Polish models load with their own model classes.
- `.github/workflows/license_check.yml` checks the licenses of the dependencies. Read the comments there before you add one.
- A pull request targets `dev`. Start its title with a conventional commit prefix such as `fix:`. `.github/workflows/conventional-label.yaml` sets the labels from the title, and the release workflow reads the labels.

## Traps

- `torch` is below 2.16 because NeMo needs `torch.jit.script`.
- The module reads the model list of NeMo at import time.
