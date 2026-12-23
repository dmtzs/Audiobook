try:
    import os
    import sys
    import pyttsx3
    import platform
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

    def generate_audio(self, speed_rate_des: float, output_path: str, spElec: str, text: str) -> None:
        speaker= pyttsx3.init()
        try:
            speaker.setProperty("rate", speed_rate_des)
            speaker.setProperty("volume", 1.0)

            if spElec == "Save and play":
                speaker.say(text)
            speaker.save_to_file(text, output_path)
            speaker.runAndWait()
        finally:
            speaker.stop()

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