try:
    import os
    import queue
    import threading
    import tempfile
    import PyPDF2
    import pygame
    import customtkinter as ctk
    import webbrowser
    import tkinter as tk
    from . import extra_methods
    from tkinter.constants import CENTER
    from tkinter import filedialog, messagebox
except ImportError as eImp:
    print(f"Ocurrió el siguiente ERROR de importación: {eImp}")


class Funciones(extra_methods.ExtraMethods):
    sis = ""
    comm = ""
    file_name = ""
    folder_name = ""
    file_ico = "Audiolib.ico"

    def __init__(self, title_app):
        self.title_app= title_app

    def GUI(self) -> None:
        banderas= [0, 0, 0, 0]# Ruta seleccionada, ruta de salida, ratio válido, nombre de salida
        conversion_results = queue.Queue()
        player_file = None
        player_paused = False
        player_temp_path = None
        selected_voice_model = ["es_MX-claude-high"]
        selected_action = ["save"]
        conversion_active = [False]

        def set_label_text(label, text: str) -> None:
            label.configure(text=text)

        def set_button_text(button, text: str) -> None:
            button.configure(text=text)

        def update_button_style(button, selected: bool) -> None:
            button.configure(
                fg_color="#6941C6" if selected else "#30384B",
                hover_color="#805AD5" if selected else "#424C62",
            )

        def update_selection_styles() -> None:
            update_button_style(save_only_button, selected_action[0] == "save")
            update_button_style(play_action_button, selected_action[0] == "play")
            update_button_style(
                english_voice_button,
                selected_voice_model[0] == "en_US-lessac-high",
            )
            update_button_style(
                spanish_voice_button,
                selected_voice_model[0] == "es_MX-claude-high",
            )
            update_button_style(english_ui_button, leng_var.get() == 1)
            update_button_style(spanish_ui_button, leng_var.get() == 2)

        def choose_action(action: str) -> None:
            if conversion_active[0]:
                return
            selected_action[0] = action
            update_selection_styles()

        def choose_voice(voice_name: str) -> None:
            if conversion_active[0]:
                return
            selected_voice_model[0] = voice_name
            update_selection_styles()

        def change_ui_language(language: int) -> None:
            if conversion_active[0]:
                return
            leng_var.set(language)
            languages()
        # ----------------Otros métodos.----------------
        

        def repo_git() -> None:
            webbrowser.open("https://github.com/dmtzs/Audiobook")

        def release_audio_player() -> None:
            nonlocal player_file, player_paused, player_temp_path

            if player_file is not None:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                player_file.close()
                player_file = None
            if player_temp_path is not None and os.path.exists(player_temp_path):
                os.remove(player_temp_path)
            player_temp_path = None
            player_paused = False

        def close_app() -> None:
            release_audio_player()
            pygame.mixer.quit()
            main_win.destroy()

        def load_audio_player(audio_path: str, is_temporary: bool) -> None:
            nonlocal player_file, player_paused, player_temp_path

            release_audio_player()
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            audio_file = open(audio_path, "rb")
            header = audio_file.read(12)
            audio_file.seek(0)
            if header.startswith(b"RIFF") and header[8:12] == b"WAVE":
                name_hint = "wav"
            elif header.startswith(b"FORM") and header[8:12] in (b"AIFF", b"AIFC"):
                name_hint = "aiff"
            elif header.startswith(b"ID3") or (
                len(header) > 1 and header[0] == 0xFF and header[1] & 0xE0 == 0xE0
            ):
                name_hint = "mp3"
            else:
                name_hint = os.path.splitext(audio_path)[1].lstrip(".")

            try:
                pygame.mixer.music.load(audio_file, name_hint)
            except Exception:
                audio_file.close()
                raise

            player_file = audio_file
            player_paused = False
            player_temp_path = audio_path if is_temporary else None
            pygame.mixer.music.set_volume(player_volume.get())
            set_label_text(
                player_status,
                "Ready" if leng_var.get() == 1 else "Listo",
            )
            player_frame.place(x=25, y=545, width=590, height=95)

        def play_pause_audio() -> None:
            nonlocal player_paused
            if player_file is None:
                return

            if player_paused:
                pygame.mixer.music.unpause()
                player_paused = False
                set_label_text(
                    player_status,
                    "Playing" if leng_var.get() == 1 else "Reproduciendo",
                )
            elif pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                player_paused = True
                set_label_text(
                    player_status,
                    "Paused" if leng_var.get() == 1 else "Pausado",
                )
                set_button_text(
                    player_play_button,
                    "Resume" if leng_var.get() == 1 else "Continuar",
                )
                return
            else:
                pygame.mixer.music.play()
                set_label_text(
                    player_status,
                    "Playing" if leng_var.get() == 1 else "Reproduciendo",
                )

            set_button_text(
                player_play_button,
                "Pause" if leng_var.get() == 1 else "Pausar",
            )
            main_win.after(250, update_playback_status)

        def update_playback_status() -> None:
            if player_file is None or player_paused:
                return
            if pygame.mixer.music.get_busy():
                main_win.after(250, update_playback_status)
            else:
                set_button_text(
                    player_play_button,
                    "Play" if leng_var.get() == 1 else "Reproducir",
                )
                set_label_text(
                    player_status,
                    "Ready" if leng_var.get() == 1 else "Listo",
                )

        def stop_audio() -> None:
            nonlocal player_paused
            if player_file is not None:
                pygame.mixer.music.stop()
            player_paused = False
            set_button_text(
                player_play_button,
                "Play" if leng_var.get() == 1 else "Reproducir",
            )
            set_label_text(
                player_status,
                "Stopped" if leng_var.get() == 1 else "Detenido",
            )

        def set_player_volume(value: str) -> None:
            volume = float(value)
            if pygame.mixer.get_init():
                pygame.mixer.music.set_volume(volume)
            volume_label = "Volume" if leng_var.get() == 1 else "Volumen"
            player_volume_label.configure(
                text=f"{volume_label}: {round(volume * 100)}%"
            )

        def open_route() -> None:
            self.file_name= filedialog.askopenfilename()

            if len(self.file_name) > 1:
                displayed_path = self.file_name
                if len(displayed_path) > 64:
                    displayed_path = f"{displayed_path[:30]}...{displayed_path[-31:]}"
                set_label_text(ruta_error, displayed_path)
                ruta_error.configure(text_color="#34D399")
                banderas[0]= 1
            else:
                set_label_text(
                    ruta_error,
                    "Choose a PDF or TXT file" if leng_var.get() == 1 else "Elige un archivo PDF o TXT",
                )
                ruta_error.configure(text_color="#F87171")
                banderas[0]= 0

        def open_route2() -> None:
            self.folder_name= filedialog.askdirectory()

            if len(self.folder_name) > 1:
                displayed_path = self.folder_name
                if len(displayed_path) > 64:
                    displayed_path = f"{displayed_path[:30]}...{displayed_path[-31:]}"
                set_label_text(ruta_error2, displayed_path)
                ruta_error2.configure(text_color="#34D399")
                banderas[1]= 1
            else:
                set_label_text(
                    ruta_error2,
                    "Choose an output folder" if leng_var.get() == 1 else "Elige carpeta de salida",
                )
                ruta_error2.configure(text_color="#F87171")
                banderas[1]= 0

        def audiobook_core() -> None:
            if conversion_active[0]:
                return
            banderas[2] = self.validate_spin_entry_name(spin_velocidad.get(), 1)
            banderas[3] = self.validate_spin_entry_name(file_nameEntry.get(), 0)
            mode = selected_action[0]
            if banderas[0] == 0:
                messagebox.showerror("ERROR", "The path to the file shouldnt be empty or should be txt or pdf only")
            elif mode == "save" and banderas[1] == 0:
                messagebox.showerror("ERROR", "The output path shouldnt be empty")
            elif banderas[2] == 0:
                messagebox.showerror("ERROR", "The ratio of the voice shouldnt be 0 or empty and also shouldnt have letters and should be a number of three digits only")
            elif mode == "save" and banderas[3] == 0:
                messagebox.showerror("ERROR", "The name of the output audio file shouldnt be empty")
            else:
                outputname= file_nameEntry.get()
                speedRateDes= int(spin_velocidad.get())
                voice_name = selected_voice_model[0]
                _, ext= os.path.splitext(self.file_name)

                input_path = self.file_name
                if mode == "save":
                    output_path = os.path.join(self.folder_name, f"{outputname}.wav")
                else:
                    try:
                        file_descriptor, output_path = tempfile.mkstemp(
                            suffix=".wav",
                            prefix="audiobook-",
                        )
                        os.close(file_descriptor)
                    except OSError as error:
                        messagebox.showerror("ERROR", str(error))
                        return

                language = leng_var.get()
                release_audio_player()
                player_frame.place_forget()
                progress_bar.stop()
                progress_bar.place_forget()
                status_label.place_forget()
                show_progress = mode == "save"
                set_label_text(
                    status_label,
                    "Preparing playback..." if language == 1 else "Preparando reproducción...",
                )
                status_label.place(x=170, y=515)
                conversion_active[0] = True
                set_button_text(
                    apply_but,
                    "Processing..." if language == 1 else "Procesando...",
                )
                apply_but.configure(state=tk.DISABLED)
                if show_progress:
                    progress_bar.set(0)
                    progress_bar.place(x=135, y=485)
                    progress_bar.start()
                    set_label_text(status_label, "Starting..." if language == 1 else "Iniciando...")
                for button in (
                    save_only_button,
                    play_action_button,
                    english_voice_button,
                    spanish_voice_button,
                    english_ui_button,
                    spanish_ui_button,
                ):
                    button.configure(state=tk.DISABLED)

                def convert_audio() -> None:
                    try:
                        if show_progress:
                            conversion_results.put(
                                (
                                    "status",
                                    "Reading PDF..." if language == 1 else "Leyendo PDF...",
                                )
                                if ext.lower() == ".pdf"
                                else (
                                    "status",
                                    "Reading TXT..." if language == 1 else "Leyendo TXT...",
                                )
                            )
                        if ext.lower() == ".pdf":
                            with open(input_path, "rb") as pdf_file:
                                pdf_reader = PyPDF2.PdfReader(pdf_file)
                                pages = pdf_reader.pages
                                page_text = []
                                for page_number, page in enumerate(pages, start=1):
                                    page_text.append(page.extract_text() or "")
                                    if show_progress:
                                        conversion_results.put(
                                            (
                                                "status",
                                                f"Reading PDF page {page_number}/{len(pages)}..."
                                                if language == 1
                                                else f"Leyendo página PDF {page_number}/{len(pages)}...",
                                            )
                                        )
                                text = "".join(page_text)
                            speed_rate = speedRateDes
                        elif ext.lower() == ".txt":
                            with open(input_path, encoding="utf8") as text_file:
                                text = text_file.read()
                            speed_rate = speedRateDes
                        else:
                            raise ValueError("Select a PDF or TXT file.")

                        if not text.strip():
                            raise ValueError("No readable text was found in the selected file.")

                        if not self.voice_model_is_downloaded(voice_name):
                            conversion_results.put(
                                (
                                    "status",
                                    "Downloading voice model (first use)..."
                                    if language == 1
                                    else "Descargando modelo de voz (primer uso)...",
                                )
                            )
                        voice_model_path = self.ensure_voice_model(voice_name)
                        conversion_results.put(
                            (
                                "status",
                                "Synthesizing audio and saving WAV..."
                                if language == 1
                                else "Generando audio y guardando WAV...",
                            )
                        )
                        self.generate_audio(speed_rate, output_path, text, voice_model_path)
                        self.remove_unused_voice_models(voice_name)
                    except Exception as error:
                        conversion_results.put(("done", error))
                    else:
                        conversion_results.put(("done", None))

                def check_conversion() -> None:
                    while True:
                        try:
                            event, result = conversion_results.get_nowait()
                        except queue.Empty:
                            main_win.after(100, check_conversion)
                            return

                        if event == "status":
                            set_label_text(status_label, result)
                            continue

                        progress_bar.stop()
                        progress_bar.set(0)
                        progress_bar.place_forget()
                        status_label.place_forget()
                        conversion_active[0] = False
                        for button in (
                            save_only_button,
                            play_action_button,
                            english_voice_button,
                            spanish_voice_button,
                            english_ui_button,
                            spanish_ui_button,
                        ):
                            button.configure(state=tk.NORMAL)
                        set_button_text(
                            apply_but,
                            "Apply" if language == 1 else "Aplicar",
                        )
                        apply_but.configure(state=tk.NORMAL)
                        if result is not None:
                            if mode == "play" and os.path.exists(output_path):
                                os.remove(output_path)
                            message = (
                                f"Audio generation failed: {result}"
                                if language == 1
                                else f"No se pudo generar el audio: {result}"
                            )
                            messagebox.showerror("ERROR", message)
                        elif mode == "save":
                            if language == 1:
                                messagebox.showinfo("Success", f"Audio saved to:\n{output_path}")
                            else:
                                messagebox.showinfo("Éxito", f"Audio guardado en:\n{output_path}")
                        else:
                            try:
                                load_audio_player(output_path, is_temporary=True)
                            except Exception as playback_error:
                                if os.path.exists(output_path):
                                    os.remove(output_path)
                                title = "Playback error" if language == 1 else "Error de reproducción"
                                message = (
                                    f"Could not load generated audio: {playback_error}"
                                    if language == 1
                                    else f"No se pudo cargar el audio generado: {playback_error}"
                                )
                                messagebox.showerror(
                                    title,
                                    message,
                                )
                            else:
                                if language == 1:
                                    messagebox.showinfo("Ready", "Use the player controls to listen.")
                                else:
                                    messagebox.showinfo("Listo", "Usa los controles para reproducir.")
                        return

                threading.Thread(target=convert_audio, daemon=True).start()
                main_win.after(100, check_conversion)
            
        # ----------------Instrucciones de la GUI principal.----------------
        ctk.set_appearance_mode("Dark")
        main_win = ctk.CTk(fg_color="#111827")
        main_win.title(self.title_app)
        main_win.resizable(width=False, height=False)
        main_win.protocol("WM_DELETE_WINDOW", close_app)
        self.comm, self.sis= self.commandSO()

        if self.sis == "Windows":
            imaIco = self.resource_path(self.file_ico)
            main_win.iconbitmap(imaIco)
        width = 680
        height = 760
        screenWidth = main_win.winfo_screenwidth()
        screenHeight = main_win.winfo_screenheight()
        left = (screenWidth - width) / 2
        top = (screenHeight - height) / 2
        main_win.geometry(f"{int(width)}x{int(height)}+{int(left)}+{int(top)}")
        main_frame = ctk.CTkFrame(
            main_win,
            width=640,
            height=720,
            corner_radius=18,
            fg_color="#1E2638",
        )
        main_frame.place(x=20, y=20)
        leng_var = tk.IntVar(value=1)

        def languages():
            if leng_var.get() == 1:
                set_label_text(title_label, "Audiobook")
                set_label_text(file_label, "Choose a PDF or TXT file")
                set_label_text(file_label2, "Choose a folder for the generated WAV")
                set_button_text(save_entry, "Browse file")
                set_button_text(save_entry2, "Browse folder")
                set_label_text(velocidad_label, "Speech speed (1-200):")
                set_label_text(file_nameLabel, "Output WAV name:")
                set_label_text(voice_language_label, "Voice language:")
                set_button_text(english_voice_button, "English (US)")
                set_button_text(spanish_voice_button, "Spanish (Mexico)")
                set_label_text(guardLabel, "Output mode:")
                set_button_text(save_only_button, "Save only")
                set_button_text(play_action_button, "Play")
                set_button_text(apply_but, "Apply")
                set_label_text(label_git, "Audiobook project:")
                set_button_text(but_git, "Open repository")
                set_label_text(player_title_label, "Audio controls")
                set_button_text(
                    player_play_button,
                    "Resume" if player_paused else "Play",
                )
                set_button_text(player_stop_button, "Stop")
                volume_label = "Volume"
            else:
                set_label_text(title_label, "Audiolibro")
                set_label_text(file_label, "Elige un archivo PDF o TXT")
                set_label_text(file_label2, "Elige carpeta para guardar el WAV")
                set_button_text(save_entry, "Buscar archivo")
                set_button_text(save_entry2, "Buscar carpeta")
                set_label_text(velocidad_label, "Velocidad de voz (1-200):")
                set_label_text(file_nameLabel, "Nombre del WAV:")
                set_label_text(voice_language_label, "Idioma de voz:")
                set_button_text(english_voice_button, "Inglés (EE. UU.)")
                set_button_text(spanish_voice_button, "Español (México)")
                set_label_text(guardLabel, "Acción:")
                set_button_text(save_only_button, "Solo guardar")
                set_button_text(play_action_button, "Reproducir")
                set_button_text(apply_but, "Aplicar")
                set_label_text(label_git, "Proyecto Audiobook:")
                set_button_text(but_git, "Abrir repositorio")
                set_label_text(player_title_label, "Controles de audio")
                set_button_text(
                    player_play_button,
                    "Continuar" if player_paused else "Reproducir",
                )
                set_button_text(player_stop_button, "Detener")
                volume_label = "Volumen"

            if not banderas[0]:
                set_label_text(
                    ruta_error,
                    "Choose a PDF or TXT file"
                    if leng_var.get() == 1
                    else "Elige un archivo PDF o TXT",
                )
            if not banderas[1]:
                set_label_text(
                    ruta_error2,
                    "Choose an output folder"
                    if leng_var.get() == 1
                    else "Elige carpeta de salida",
                )
            set_label_text(
                player_volume_label,
                f"{volume_label}: {round(player_volume.get() * 100)}%",
            )
            update_selection_styles()
        # ----------------Componentes del frame----------------
        # ----------------Rutas----------------
        title_label = ctk.CTkLabel(
            main_frame,
            text="Audiobook",
            width=320,
            height=42,
            font=("Jost", 27),
            text_color="#F8FAFC",
        )
        title_label.place(relx=0.5, y=28, anchor=CENTER)

        english_ui_button = ctk.CTkButton(
            master=main_frame,
            text="English",
            width=82,
            height=30,
            font=("Jost", 11),
            command=lambda: change_ui_language(1),
        )
        english_ui_button.place(x=440, y=16)
        spanish_ui_button = ctk.CTkButton(
            master=main_frame,
            text="Español",
            width=82,
            height=30,
            font=("Jost", 11),
            command=lambda: change_ui_language(2),
        )
        spanish_ui_button.place(x=530, y=16)

        file_label = ctk.CTkLabel(
            main_frame,
            text="Choose a PDF or TXT file",
            width=580,
            height=28,
            font=("Jost", 15),
            text_color="#E2E8F0",
        )
        file_label.place(x=30, y=66)

        ruta_error = ctk.CTkLabel(
            main_frame,
            text="Choose a PDF or TXT file",
            width=455,
            height=34,
            font=("Jost", 10),
            text_color="#F87171",
        )
        ruta_error.place(x=160, y=105)

        save_entry = ctk.CTkButton(
            master=main_frame,
            text="Browse file",
            width=115,
            height=34,
            corner_radius=9,
            fg_color="#39465F",
            hover_color="#4B5B78",
            font=("Jost", 11),
            command=open_route,
        )
        save_entry.place(x=30, y=105)

        file_label2 = ctk.CTkLabel(
            main_frame,
            text="Choose a folder for the generated WAV",
            width=580,
            height=28,
            font=("Jost", 15),
            text_color="#E2E8F0",
        )
        file_label2.place(x=30, y=160)

        ruta_error2 = ctk.CTkLabel(
            main_frame,
            text="Choose an output folder",
            width=455,
            height=34,
            font=("Jost", 10),
            text_color="#F87171",
        )
        ruta_error2.place(x=160, y=199)

        save_entry2 = ctk.CTkButton(
            master=main_frame,
            text="Browse folder",
            width=115,
            height=34,
            corner_radius=9,
            fg_color="#39465F",
            hover_color="#4B5B78",
            font=("Jost", 11),
            command=open_route2,
        )
        save_entry2.place(x=30, y=199)

        velocidad_label = ctk.CTkLabel(
            main_frame,
            text="Speech speed (1-200):",
            width=230,
            height=32,
            font=("Jost", 13),
            text_color="#E2E8F0",
        )
        velocidad_label.place(x=30, y=252)
        spin_velocidad = ctk.CTkEntry(
            main_frame,
            width=150,
            height=36,
            corner_radius=9,
            text_color="#F8FAFC",
            fg_color="#111827",
        )
        spin_velocidad.place(x=295, y=250)
        spin_velocidad.insert(0, "130")

        file_nameLabel = ctk.CTkLabel(
            main_frame,
            text="Output WAV name:",
            width=230,
            height=32,
            font=("Jost", 13),
            text_color="#E2E8F0",
        )
        file_nameLabel.place(x=30, y=305)
        file_nameEntry = ctk.CTkEntry(
            main_frame,
            width=310,
            height=36,
            corner_radius=9,
            text_color="#F8FAFC",
            fg_color="#111827",
        )
        file_nameEntry.place(x=295, y=303)
        file_nameEntry.insert(0, "output")
        file_nameEntry.focus_set()

        guardLabel = ctk.CTkLabel(
            main_frame,
            text="Output mode:",
            width=230,
            height=32,
            font=("Jost", 13),
            text_color="#E2E8F0",
        )
        guardLabel.place(x=30, y=357)
        save_only_button = ctk.CTkButton(
            master=main_frame,
            text="Save only",
            width=145,
            height=36,
            command=lambda: choose_action("save"),
        )
        save_only_button.place(x=295, y=355)
        play_action_button = ctk.CTkButton(
            master=main_frame,
            text="Play",
            width=145,
            height=36,
            command=lambda: choose_action("play"),
        )
        play_action_button.place(x=450, y=355)

        voice_language_label = ctk.CTkLabel(
            main_frame,
            text="Voice language:",
            width=230,
            height=32,
            font=("Jost", 13),
            text_color="#E2E8F0",
        )
        voice_language_label.place(x=30, y=412)
        english_voice_button = ctk.CTkButton(
            master=main_frame,
            text="English (US)",
            width=145,
            height=36,
            command=lambda: choose_voice("en_US-lessac-high"),
        )
        english_voice_button.place(x=295, y=410)
        spanish_voice_button = ctk.CTkButton(
            master=main_frame,
            text="Spanish (Mexico)",
            width=145,
            height=36,
            command=lambda: choose_voice("es_MX-claude-high"),
        )
        spanish_voice_button.place(x=450, y=410)

        apply_but = ctk.CTkButton(
            master=main_frame,
            text="Apply",
            width=150,
            height=42,
            corner_radius=12,
            fg_color="#6941C6",
            hover_color="#805AD5",
            font=("Jost", 14),
            command=audiobook_core,
        )
        apply_but.place(x=245, y=462)

        progress_bar = ctk.CTkProgressBar(
            master=main_frame,
            width=370,
            height=14,
            progress_color="#8B5CF6",
            fg_color="#30384B",
            border_color="#30384B",
            mode="indeterminate",
        )
        progress_bar.set(0)
        progress_bar.place_forget()
        status_label = ctk.CTkLabel(
            main_frame,
            text="",
            width=400,
            height=24,
            font=("Jost", 10),
            text_color="#C4B5FD",
        )
        status_label.place_forget()

        player_frame = ctk.CTkFrame(
            main_frame,
            width=590,
            height=95,
            corner_radius=12,
            fg_color="#273249",
        )
        player_title_label = ctk.CTkLabel(
            player_frame,
            text="Audio controls",
            width=180,
            height=24,
            font=("Jost", 12),
            text_color="#E2E8F0",
        )
        player_title_label.place(x=15, y=5)
        player_play_button = ctk.CTkButton(
            master=player_frame,
            text="Play",
            width=95,
            height=34,
            command=play_pause_audio,
        )
        player_play_button.place(x=15, y=43)
        player_stop_button = ctk.CTkButton(
            master=player_frame,
            text="Stop",
            width=95,
            height=34,
            fg_color="#39465F",
            hover_color="#4B5B78",
            command=stop_audio,
        )
        player_stop_button.place(x=120, y=43)
        player_volume_label = ctk.CTkLabel(
            player_frame,
            text="Volume: 100%",
            width=110,
            height=24,
            font=("Jost", 10),
            text_color="#E2E8F0",
        )
        player_volume_label.place(x=230, y=48)
        player_volume = ctk.CTkSlider(
            master=player_frame,
            width=145,
            height=18,
            button_color="#8B5CF6",
            button_hover_color="#A78BFA",
            fg_color="#475569",
            command=set_player_volume,
        )
        player_volume.place(x=345, y=50)
        player_status = ctk.CTkLabel(
            player_frame,
            text="Ready",
            width=90,
            height=24,
            font=("Jost", 10),
            text_color="#C4B5FD",
        )
        player_status.place(x=490, y=48)
        player_frame.place_forget()
        player_volume.set(1.0)

        label_git = ctk.CTkLabel(
            main_frame,
            text="Audiobook project:",
            width=250,
            height=28,
            font=("Jost", 10),
            text_color="#94A3B8",
        )
        label_git.place(x=30, y=670)
        but_git = ctk.CTkButton(
            master=main_frame,
            text="Open repository",
            width=145,
            height=32,
            corner_radius=9,
            fg_color="#39465F",
            hover_color="#4B5B78",
            font=("Jost", 10),
            command=repo_git,
        )
        but_git.place(x=465, y=667)
        update_selection_styles()

        main_win.mainloop()