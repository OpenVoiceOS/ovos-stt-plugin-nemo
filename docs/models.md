# Models

<!-- agent-hint
covers: model selection, default model of each language, model names, downloads
source: ovos_stt_plugin_nemo/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

This page tells you which model the plugin loads and where the model file comes from. Use it to select a model other than the default.

## Select a model

Set `model` in the plugin section of `mycroft.conf`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-nemo",
    "ovos-stt-plugin-nemo": {
      "model": "stt_eu_conformer_ctc_large"
    }
  }
}
```

The value is a model name, the path of a `.nemo` file, or the address of a `.nemo` file. The plugin loads one model when it starts.

## Selection order

```mermaid
flowchart TD
  A{model is set?} -- yes --> C{NeMo lists the name?}
  A -- no --> B{the language has a default?}
  B -- no --> E[ValueError]
  B -- yes --> C
  C -- yes --> D[NeMo from_pretrained]
  C -- no --> F[replace a known name with its address]
  F --> G{value starts with http?}
  G -- yes --> H[download the file]
  G -- no --> I{the file exists?}
  I -- no --> K[FileNotFoundError]
  I -- yes --> J[NeMo restore_from]
  H --> J
```

1. If `model` is not set, the plugin takes the default model of the language. A language without a default model raises `ValueError`.
2. If `EncDecCTCModel.list_available_models()` of NeMo gives the name, NeMo loads the model with `from_pretrained`.
3. If not, and the name is in the address table of the plugin, the plugin uses that address.
4. The plugin downloads a value that starts with `http`.
5. Each other value must be the path of a file. The plugin does not expand `~`. A path without a file raises `FileNotFoundError`.
6. NeMo loads the file with `ASRModel.restore_from`, with the model class that the file names.

## Default model of each language

The plugin reads the part of the language tag before the first `-`. The leader languages of OpenVoiceOS are first.

| Language tag | Code | Default model |
| :--- | :--- | :--- |
| pt-PT | `pt` | `stt_pt_citrinet_512_gamma_0_25` |
| pt-BR | `pt` | `stt_pt_citrinet_512_gamma_0_25` |
| es-CO | `es` | `stt_es_citrinet_512_gamma_0_25` |
| fr-FR | `fr` | `stt_fr_citrinet_512_gamma_0_25` |
| it-IT | `it` | `stt_it_citrinet_512_gamma_0_25` |
| de-DE | `de` | `stt_de_citrinet_512_gamma_0_25` |
| nl-NL | `nl` | `stt_nl_citrinet_512_gamma_0_25` |
| da-DK | `da` | not supported |
| kab | `kab` | not supported |
| hi-IN | `hi` | not supported |
| bn-IN | `bn` | not supported |
| mwr | `mwr` | not supported |
| be | `be` | `stt_be_conformer_ctc_large` |
| ca | `ca` | `stt_ca_citrinet_512_gamma_0_25` |
| en | `en` | `stt_en_citrinet_512_gamma_0_25` |
| eo | `eo` | `stt_eo_conformer_ctc_large` |
| eu | `eu` | `stt_eu_conformer_ctc_large` |
| fa | `fa` | `stt_fa_fastconformer_hybrid_large` |
| hr | `hr` | `stt_hr_conformer_ctc_large` |
| pl | `pl` | `stt_pl_fastconformer_hybrid_large_pc` |
| ru | `ru` | `stt_ru_conformer_ctc_large` |
| rw | `rw` | `stt_rw_conformer_ctc_large` |
| ua | `ua` | `stt_ua_fastconformer_hybrid_large_pc` |
| uk | `uk` | `stt_uk_citrinet_512_gamma_0_25` |
| zh | `zh` | `stt_zh_citrinet_1024_gamma_0_25` |

"Not supported" means that the language has no default model. You can set `model` for such a language.

The code of Ukrainian is `uk`. The table also has the key `ua`, with a different Ukrainian model. To use that model with a `uk` tag, set `model` to its name.

## Other model names

The address table of the plugin holds more names than the defaults. Run this command in a clone of the repository to print each name and its address:

```bash
sed -n '/^MODEL2URL = {/,/^}/p' ovos_stt_plugin_nemo/__init__.py
```

The addresses point at Hugging Face repositories of these publishers:

- [nvidia](https://huggingface.co/nvidia)
- [neongeckocom](https://huggingface.co/neongeckocom), for `ca`, `de`, `en`, `es`, `fr`, `it`, `nl`, `pt` and `uk`
- [HiTZ](https://huggingface.co/HiTZ), for Basque
- projecte-aina, for Catalan

The name `stt-ca-citrinet-512` points at a repository of projecte-aina that is not public. The plugin sends no access token, so it cannot download that file. For Catalan, use the default model.

## Downloads

When NeMo lists the name of the model, NeMo downloads the file and saves it in its own cache folder. The list depends on the version of NeMo.

The plugin saves a file that it downloads in `~/.local/share/nemo_stt_models`. If `XDG_DATA_HOME` holds an absolute path, the folder is `$XDG_DATA_HOME/nemo_stt_models`. The file name is the last part of the address. If that file exists, the plugin does not download it again.

The plugin does not check a file that it downloads. If such a download stops before the end, delete the file from that folder and start the plugin again.

---
[Home](index.md) · [Next →](python.md)
