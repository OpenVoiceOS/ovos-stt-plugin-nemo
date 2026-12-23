from pathlib import Path

import pytest
from ovos_plugin_manager.utils.audio import AudioFile

from ovos_stt_plugin_nemo import NemoSTT


@pytest.fixture
def command():
    with AudioFile(str(Path(__file__).parent / "fixtures" / "command.wav")) as source:
        return source.read()


def test_the_default_english_model_transcribes_a_command(command):
    text = NemoSTT({"lang": "en-US"}).execute(command)

    assert text.lower().strip(" ?.") == "what time is it in london"


@pytest.mark.parametrize("lang, kind", [
    ("zh-CN", "EncDecCTCModel"),  # characters, without a tokenizer
    ("pl-PL", "EncDecHybridRNNTCTCBPEModel"),
])
def test_a_model_of_another_class_loads_and_gives_text(command, lang, kind):
    stt = NemoSTT({"lang": lang})

    assert type(stt.asr_model).__name__ == kind
    assert isinstance(stt.execute(command), str)
