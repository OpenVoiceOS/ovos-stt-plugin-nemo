# Use from Python

<!-- agent-hint
covers: the NemoSTT class, its members, its errors, the GPU setting
source: ovos_stt_plugin_nemo/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/models.md
-->

This page tells you what the class `NemoSTT` does when your own code calls it. For a full example, see the [README](../README.md#example).

## Create the engine

`NemoSTT(config)` takes the content of the plugin section, not the full `mycroft.conf`. The keys are in the [README](../README.md#configuration). The constructor loads the model. Without a `lang` key, the language comes from the OpenVoiceOS session.

The import of `ovos_stt_plugin_nemo` imports NeMo and reads the model list of NeMo.

## Members

| Member | Result |
| :--- | :--- |
| `execute(audio, language=None)` | The text of the audio, or `None` when NeMo gives no result. |
| `transcribe(audio, lang=None)` | A list with one pair, the text and the confidence `1.0`. The base class gives this method. |
| `available_languages` | The set of language codes that have a default model. |
| `download(url)` | A static method. It downloads a `.nemo` file and returns its path. |

`execute` takes an `AudioData` object of ovos-plugin-manager. It writes the audio to a temporary WAV file and gives that file to NeMo. When the decoding settings of a model ask NeMo for a list of alternatives, `execute` returns the first NeMo `Hypothesis` object, not its text.

The `language` argument does not change the model. One instance holds one model. To transcribe a second language, create a second instance. The plugin does not stream: it transcribes complete audio.

## Errors

| Error | When | Message |
| :--- | :--- | :--- |
| `ValueError` | no `model` is set and the language has no default model | `'lang' <lang> not supported, a 'model' needs to be explicitly set in config file` |
| `FileNotFoundError` | `model` is not a known name, an address or a file | `'model' file does not exist - <model>` |

A download that gets an HTTP error status raises `requests.HTTPError`.

## GPU

With `use_cuda` set to `true`, the plugin moves the model to the GPU when `torch.cuda.is_available()` is true. If not, it logs `'use_cuda' is set in config, but GPU is not available`.

With `use_cuda` set to `false`, the plugin does not move the model. The model stays on the device that NeMo selects at load.

---
[← Prev](models.md) · [Home](index.md)
