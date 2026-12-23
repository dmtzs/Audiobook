try:
    import os
    import sys
    import platform
    import wave
    from piper_tts import PiperVoice, SynthesisConfig
except ImportError as e_imp:
    print(f"Ocurrió el siguiente ERROR de importación en el archivo {__file__}: {e_imp}")

class ExtraMethods():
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