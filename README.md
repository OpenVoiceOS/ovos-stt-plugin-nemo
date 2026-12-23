# OVOS NeMo STT

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example
source: ovos_stt_plugin_nemo/__init__.py, pyproject.toml, test/test_transcribe.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text (STT) plugin transcribes speech with [NVIDIA NeMo](https://docs.nvidia.com/nemo-framework/user-guide/latest/nemotoolkit/asr/models.html) models. The model runs on your machine. A GPU is **strongly recommended**.

## Install

```bash
uv pip install --prerelease=allow ovos-stt-plugin-nemo
```

Run this command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. The flag is necessary because 0.2.7a1, a prerelease, is the first release with the dependencies and the default models on these pages.

The plugin downloads a model at the first load, so that load needs internet access. A local `.nemo` file needs no download.

With prereleases allowed, no model loads on Python 3.13. See [issue #46](https://github.com/OpenVoiceOS/ovos-stt-plugin-nemo/issues/46).

## Configuration

Add this to `mycroft.conf`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-nemo",
    "ovos-stt-plugin-nemo": {
      "use_cuda": false
    }
  }
}
```

All keys go in the `ovos-stt-plugin-nemo` section. All keys are optional.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `model` | the default model of `lang` | A model name, the path of a `.nemo` file, or the address of a `.nemo` file. |
| `lang` | the `lang` of `stt`, else the global `lang` | Selects the default model. The plugin uses the part before the first `-`. |
| `use_cuda` | `false` | Moves the model to the GPU. Without CUDA, the plugin logs a warning and continues. |
| `batch_size` | `8` | The batch size that the plugin gives to NeMo. Each call transcribes one file. |

[Models](docs/models.md) gives the default model of each language.

## Example

Run this code in a clone of this repository. The file `test/fixtures/command.wav` holds a spoken command.

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_nemo import NemoSTT

stt = NemoSTT({"lang": "en-US"})
with AudioFile("test/fixtures/command.wav") as source:
    audio = source.read()
print(stt.execute(audio).lower().strip(" ?."))
```

Output:

```text
what time is it in london
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Models](docs/models.md) | how the plugin selects a model, the default model of each language, and the downloads |
| [Use from Python](docs/python.md) | the class, its return values and its errors |
| [OVOS technical manual: STT plugins reference](https://openvoiceos.github.io/beta-technical-manual/stt-plugins-reference/) | this plugin among the other OpenVoiceOS STT plugins |

## Related projects

[ovos-stt-plugin-onnx-asr](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr) runs NeMo models that are exported to ONNX. It does not need PyTorch.

## Credits

TigreGotico developed this plugin for OpenVoiceOS under the [ILENIA](https://proyectoilenia.es) project.

<img src="img.png" width="128"/>

> The Ministerio para la Transformación Digital y de la Función Pública and the Plan de Recuperación, Transformación y Resiliencia funded this plugin. The EU funded it through NextGenerationEU, within the framework of the project [ILENIA](https://proyectoilenia.es), reference 2022/TL22/00215337.

<img src="img_1.png"  width="64"/>

The [HiTZ/Aholab Basque speech-to-text model Conformer-CTC](https://huggingface.co/HiTZ/stt_eu_conformer_ctc_large) was trained on a composite dataset of 548 hours of Basque speech. The model was fine-tuned from a pre-trained Spanish `stt_es_conformer_ctc_large` model. It is a non-autoregressive "large" variant of Conformer, with around 121 million parameters.

> The Ministerio de Transformación Digital and the Plan de Recuperación, Transformación y Resiliencia partially funded this project, reference 2022/TL22/00215335. The European Union funded it through NextGenerationEU ILENIA, and the Basque Government funded it through the project IkerGaitu. The model was trained at Hyperion, a high-performance computing (HPC) system hosted by the DIPC Supercomputing Center.

<img src="img_3.png"  width="128"/>

> The Generalitat de Catalunya funded [projecte-aina/stt-ca-citrinet-512](https://huggingface.co/projecte-aina/stt-ca-citrinet-512) within the framework of [Projecte AINA](https://politiquesdigitals.gencat.cat/ca/economia/catalonia-ai/aina).

<img src="img_2.png"  width="64"/>

[NeonGeckoCom](https://github.com/NeonGeckoCom) provides [models](https://huggingface.co/collections/neongeckocom/neon-stt-663ca3c1a55b063463cb0167) for `ca`, `de`, `en`, `es`, `fr`, `it`, `nl`, `pt` and `uk`.

## License

The plugin has the Apache-2.0 license. See [LICENSE](LICENSE). Each model has its own license, so read the model card of the model that you use.
