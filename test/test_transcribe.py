from pathlib import Path

from ovos_plugin_manager.utils.audio import AudioFile

from ovos_stt_plugin_nemo import NemoSTT


def test_the_default_english_model_transcribes_a_command():
    with AudioFile(str(Path(__file__).parent / "fixtures" / "command.wav")) as source:
        audio = source.read()

    text = NemoSTT({"lang": "en-US"}).execute(audio)

    assert text.lower().strip(" ?.") == "what time is it in london"
