from pathlib import Path

try:
    import os
    import sys
    import platform
    import wave
    from piper_tts import PiperVoice, SynthesisConfig
    from piper_tts.download_voices import download_voice
except ImportError as e_imp:
    print(f"Ocurrió el siguiente ERROR de importación en el archivo {__file__}: {e_imp}")

class ExtraMethods():
    piper_voice_models = {
        "en_US-lessac-high": "English (US)",
        "es_MX-claude-high": "Español (México)",
    }

    def resource_path(self, relativePath: str) -> str:
        basePath= getattr(
            sys,
            "_MEIPASS",
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        )
        return os.path.join(basePath, relativePath)

    def commandSO(self) -> tuple[str, str]:
        sistema= platform.system()

        if sistema== "Windows":
            return "cls", sistema
        else:
            return "clear", sistema

    def voice_model_path(self, voice_name: str) -> str:
        return os.path.join(
            os.path.expanduser("~"),
            ".audiobook",
            "voices",
            f"{voice_name}.onnx",
        )

    def voice_model_is_downloaded(self, voice_name: str) -> bool:
        model_path = self.voice_model_path(voice_name)
        return all(
            os.path.isfile(path) and os.path.getsize(path) > 0
            for path in (model_path, f"{model_path}.json")
        )

    def ensure_voice_model(self, voice_name: str) -> str:
        model_path = Path(self.voice_model_path(voice_name))
        model_path.parent.mkdir(parents=True, exist_ok=True)
        downloaded_voice = download_voice(voice_name, model_path.parent)
        downloaded_model_path = model_path.parent / f"{downloaded_voice}.onnx"
        if not self.voice_model_is_downloaded(downloaded_voice):
            raise OSError(f"Piper voice model was not downloaded: {downloaded_voice}")
        return str(downloaded_model_path)

    def remove_unused_voice_models(self, active_voice: str) -> None:
        model_directory = Path(self.voice_model_path(active_voice)).parent
        for voice_name in self.piper_voice_models:
            if voice_name == active_voice:
                continue
            for extension in (".onnx", ".onnx.json"):
                (model_directory / f"{voice_name}{extension}").unlink(missing_ok=True)

    def generate_audio(
        self,
        speed_rate_des: int,
        output_path: str,
        text: str,
        voice_model_path: str,
    ) -> None:
        voice = PiperVoice.load(voice_model_path)
        length_scale = max(0.5, min(2.0, 130 / speed_rate_des))
        synthesis_config = SynthesisConfig(
            length_scale=length_scale,
            sentence_silence=0.25,
        )

        with wave.open(output_path, "wb") as wav_file:
            voice.synthesize_wav(text, wav_file, syn_config=synthesis_config)

    def validate_spin_entry_name(self, act_name: str, bande: int) -> int:
        if act_name== "":
            print("Entro aqui")
            return 0

        elif act_name.isspace():
            return 0

        elif act_name == "0" and bande== 1:
            return 0
        
        elif not act_name.isnumeric() and bande== 1:
            return 0

        elif (act_name.isnumeric()) and (bande== 1) and (len(act_name)>3):
            return 0

        else:
            return 1