try:
    import os
    import queue
    import threading
    import tempfile
    import PyPDF2
    import pygame
    import webbrowser
    import tkinter as tk
    from . import extra_methods
    from tkinter.constants import CENTER
    from tkinter import ttk, filedialog, messagebox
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
        self.voice_model_path = ""

    def GUI(self) -> None:
        banderas= [0, 0, 0, 0]# Ruta seleccionada, ruta de salida, ratio válido, nombre de salida
        conversion_results = queue.Queue()
        player_file = None
        player_paused = False
        player_temp_path = None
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
            pygame.mixer.music.set_volume(player_volume.get() / 100)
            player_status.config(text="Ready" if leng_var.get() == 1 else "Listo")
            player_frame.place(x=10, y=420, width=480, height=85)

        def play_pause_audio() -> None:
            nonlocal player_paused
            if player_file is None:
                return

            if player_paused:
                pygame.mixer.music.unpause()
                player_paused = False
                player_status.config(text="Playing" if leng_var.get() == 1 else "Reproduciendo")
            elif pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                player_paused = True
                player_status.config(text="Paused" if leng_var.get() == 1 else "Pausado")
                player_play_button.config(text="Resume" if leng_var.get() == 1 else "Continuar")
                return
            else:
                pygame.mixer.music.play()
                player_status.config(text="Playing" if leng_var.get() == 1 else "Reproduciendo")

            player_play_button.config(text="Pause" if leng_var.get() == 1 else "Pausar")
            main_win.after(250, update_playback_status)

        def update_playback_status() -> None:
            if player_file is None or player_paused:
                return
            if pygame.mixer.music.get_busy():
                main_win.after(250, update_playback_status)
            else:
                player_play_button.config(text="Play" if leng_var.get() == 1 else "Reproducir")
                player_status.config(text="Ready" if leng_var.get() == 1 else "Listo")

        def stop_audio() -> None:
            nonlocal player_paused
            if player_file is not None:
                pygame.mixer.music.stop()
            player_paused = False
            player_play_button.config(text="Play" if leng_var.get() == 1 else "Reproducir")
            player_status.config(text="Stopped" if leng_var.get() == 1 else "Detenido")

        def set_player_volume(value: str) -> None:
            if pygame.mixer.get_init():
                pygame.mixer.music.set_volume(float(value) / 100)

        def browse_voice_model() -> None:
            model_path = filedialog.askopenfilename(
                title="Selecciona modelo de voz Piper" if leng_var.get() == 2 else "Select Piper voice model",
                filetypes=[("Piper ONNX model", "*.onnx")],
            )
            if not model_path:
                return
            if not os.path.isfile(f"{model_path}.json"):
                messagebox.showerror(
                    "Modelo de voz inválido" if leng_var.get() == 2 else "Invalid voice model",
                    "El archivo .onnx.json correspondiente debe estar junto al modelo."
                    if leng_var.get() == 2
                    else "The matching .onnx.json configuration file must be next to the model.",
                )
                return

            self.voice_model_path = model_path
            voice_model_label.config(text=os.path.basename(model_path))

        def open_route() -> None:
            self.file_name= filedialog.askopenfilename()

            if len(self.file_name) > 1:
                ruta_error.config(text= self.file_name, fg= "green", font= ("jost", 8))
                banderas[0]= 1
            else:
                ruta_error.config(text= "Please choose a file", fg= "red", font= ("jost", 8))
                banderas[0]= 0

        def open_route2() -> None:
            self.folder_name= filedialog.askdirectory()

            if len(self.folder_name) > 1:
                ruta_error2.config(text= self.folder_name, fg= "green", font= ("jost", 8))
                banderas[1]= 1
            else:
                ruta_error2.config(text= "Please choose a path", fg= "red", font= ("jost", 8))
                banderas[1]= 0

        def audiobook_core() -> None:
            if banderas[0]== 0:
                messagebox.showerror("ERROR", "The path to the file shouldnt be empty or should be txt or pdf only")
            elif not self.voice_model_path:
                messagebox.showerror(
                    "ERROR",
                    "Primero selecciona un modelo Piper."
                    if leng_var.get() == 2
                    else "Select a Piper voice model first.",
                )
            elif guard_comb.get() not in ("Play", "Reproducir") and banderas[1]== 0:
                messagebox.showerror("ERROR", "The output path shouldnt be empty")
            elif banderas[2]== 0:
                messagebox.showerror("ERROR", "The ratio of the voice shouldnt be 0 or empty and also shouldnt have letters and should be a number of three digits only")
            elif guard_comb.get() not in ("Play", "Reproducir") and banderas[3]== 0:
                messagebox.showerror("ERROR", "The name of the output audio file shouldnt be empty")
            else:
                outputname= file_nameEntry.get()
                speedRateDes= int(spin_velocidad.get())
                voice_model_path = self.voice_model_path
                _, ext= os.path.splitext(self.file_name)
                mode = "play" if guard_comb.get() in ("Play", "Reproducir") else "save"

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
                if show_progress:
                    progress_bar.configure(mode="indeterminate", value=0)
                    progress_bar.place(x=130, y=420)
                    progress_bar.start(12)
                    status_label.place(x=145, y=445)
                    status_label.config(text="Starting..." if language == 1 else "Iniciando...")
                apply_but.config(state=tk.DISABLED)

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

                        if show_progress:
                            conversion_results.put(
                                (
                                    "status",
                                    "Synthesizing audio and saving WAV..."
                                    if language == 1
                                    else "Generando audio y guardando WAV...",
                                )
                            )
                        self.generate_audio(speed_rate, output_path, text, voice_model_path)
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
                            status_label.config(text=result)
                            continue

                        progress_bar.stop()
                        progress_bar.place_forget()
                        status_label.place_forget()
                        apply_but.config(state=tk.NORMAL)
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
            
        def validate_spin_ratio(*args) -> None:
            actRatio= spin_velocidad.get()

            banderas[2]= self.validate_spin_entry_name(actRatio, 1)
        
        def validate_entry_name(*args) -> None:
            nameFile= file_nameEntryText.get()

            banderas[3]= self.validate_spin_entry_name(nameFile, 0)

        # ----------------Instrucciones de la GUI principal.----------------
        main_win = tk.Tk()
        main_win.title(self.title_app)
        main_win.resizable(width= False, height= False)
        main_win.protocol("WM_DELETE_WINDOW", close_app)
        self.comm, self.sis= self.commandSO()

        if self.sis == "Windows":
            imaIco = self.resource_path(self.file_ico)
            main_win.iconbitmap(imaIco)
        screenWidth = main_win.winfo_screenwidth()# Ancho del área de visualización
        screenHeight = main_win.winfo_screenheight()# Alto del área de visualización

        if self.sis== "Windows":
            width= 500
            height= 550
        else:
            width= 1000
            height= 1050
        left = (screenWidth - width) / 2
        top = (screenHeight - height) / 2
        main_win.geometry(f"{int(width)}x{int(height)}+{int(left)}+{int(top)}")

        def languages():
            radioOp= leng_var.get()
            selected_mode = "play" if guard_comb.get() in ("Play", "Reproducir") else "save"

            if radioOp== 1:
                title_label.config(text= "Audiobook")
                file_label.config(text= "Choose file to read")
                file_label2.config(text= "Choose path to save output file")
                save_entry.config(text= "File")
                save_entry2.config(text= "Path")
                velocidad_label.config(text= "Enter speed rate of the voice:")
                file_nameLabel.config(text= "Enter the name of the WAV file:")
                voice_model_button.config(text="Piper voice model")
                voice_model_label.config(
                    text=os.path.basename(self.voice_model_path)
                    if self.voice_model_path
                    else "No model selected"
                )
                guardLabel.config(text="Action:")
                guard_comb.config(values=["Save only", "Play"])
                guard_comb.set("Play" if selected_mode == "play" else "Save only")
                apply_but.config(text="Apply")
                label_git.config(text= "Repository of the program:")
                but_git.config(text= "Repository")
                player_frame.config(text="Audio controls")
                player_play_button.config(text="Play")
                player_stop_button.config(text="Stop")
                player_volume_label.config(text="Volume")

                spin_velocidad.place(x= 240, y= 233)
                file_nameEntry.config(width= 40)
                file_nameEntry.place(x= 240, y= 273.4)
            else:
                title_label.config(text= "Audiolibro")
                file_label.config(text= "Elige el archivo a leer")
                file_label2.config(text= "Elige la ruta para guardar el archivo resultante")
                save_entry.config(text= "Archivo")
                save_entry2.config(text= "Ruta")
                velocidad_label.config(text= "Ingresa tasa de velocidad de la voz:")
                file_nameLabel.config(text= "Ingresa nombre del archivo WAV:")
                voice_model_button.config(text="Modelo de voz Piper")
                voice_model_label.config(
                    text=os.path.basename(self.voice_model_path)
                    if self.voice_model_path
                    else "Ningún modelo seleccionado"
                )
                guardLabel.config(text="Acción:")
                guard_comb.config(values=["Solo guardar", "Reproducir"])
                guard_comb.set("Reproducir" if selected_mode == "play" else "Solo guardar")
                apply_but.config(text="Aplicar")
                label_git.config(text= "Repositorio del programa:")
                but_git.config(text= "Repositorio")
                player_frame.config(text="Controles de audio")
                player_play_button.config(text="Reproducir")
                player_stop_button.config(text="Detener")
                player_volume_label.config(text="Volumen")

                spin_velocidad.place(x= 285, y= 233)
                file_nameEntry.config(width= 36)
                file_nameEntry.place(x= 260, y= 273.4)
        # ----------------Componentes del frame----------------
        # ----------------Rutas----------------
        title_label = tk.Label(main_win, fg= "purple", text= "Audiobook", font= ("jost", 25))
        title_label.place(relx= 0.5, y= 25, anchor= CENTER)

        file_label = tk.Label(main_win, fg= "black", text= "Choose file to read", font= ("jost", 15))
        file_label.place(relx= 0.5, y= 78, anchor= CENTER)

        ruta_error= tk.Label(main_win, fg= "red", text= "Select a file", font= ("jost", 8))
        ruta_error.place(x= 90, y= 102)

        save_entry = tk.Button(main_win, fg= "white", width= 10, bg= "#794ECF", text= "File", takefocus= False, command= open_route)
        save_entry.place(x= 10, y= 100)

        file_label2= tk.Label(main_win, fg= "black", text= "Choose path to save output file", font= ("jost", 15))
        file_label2.place(relx= 0.5, y= 150, anchor= CENTER)

        ruta_error2= tk.Label(main_win, fg= "red", text= "Select a path", font= ("jost", 8))
        ruta_error2.place(x= 90, y= 182)

        save_entry2= tk.Button(main_win, fg= "white", width= 10, bg= "#794ECF", text= "Path", takefocus= False, command= open_route2)
        save_entry2.place(x= 10, y= 180)

        # ----------------Resto de componentes----------------
        velocidad_label = tk.Label(main_win, fg= "black", text= "Enter speed rate of the voice:", font= ("jost", 13))
        velocidad_label.place(x= 10, y= 230)

        spin_vel_var = tk.StringVar()
        spin_velocidad= tk.Spinbox(main_win, from_= 1, to= 200, width= 15, textvariable= spin_vel_var)
        spin_velocidad.place(x= 240, y= 233)
        spin_vel_var.trace_add("write", validate_spin_ratio)
        spin_vel_var.set("130")

        file_nameLabel= tk.Label(main_win, fg= "black", text= "Enter the name of the WAV file:", font= ("jost", 13))
        file_nameLabel.place(x= 10, y= 270)

        file_nameEntryText= tk.StringVar()
        file_nameEntry= tk.Entry(main_win, width= 40, textvariable= file_nameEntryText)
        file_nameEntry.focus()
        file_nameEntry.place(x= 240, y= 273.4)
        file_nameEntryText.trace_add("write", validate_entry_name)
        file_nameEntryText.set("output")

        voice_model_button = tk.Button(
            main_win,
            text="Piper voice model",
            command=browse_voice_model,
        )
        voice_model_button.place(x=10, y=350)
        voice_model_label = tk.Label(main_win, fg="gray", text="No model selected")
        voice_model_label.place(x=180, y=350)

        guardLabel = tk.Label(
            main_win,
            fg="black",
            text="Action:",
            font=("jost", 13),
        )
        guardLabel.place(x=10, y=315)
        mode_var = tk.StringVar(value="Save only")
        guard_comb = ttk.Combobox(
            main_win,
            values=["Save only", "Play"],
            state="readonly",
            textvariable=mode_var,
            width=18,
        )
        guard_comb.place(x=240, y=316.5)

        leng_var = tk.IntVar()
        leng_var.set(1)

        lenguaje_en = tk.Radiobutton(main_win, text= "English", variable= leng_var, value= 1, takefocus= False, command= languages)
        lenguaje_en.place(x= 395, y= 5)

        lenguaje_es = tk.Radiobutton(main_win, text= "Español", variable= leng_var, value= 2, takefocus= False, command= languages)
        lenguaje_es.place(x= 395, y= 30)

        apply_but = tk.Button(main_win, fg= "white", width= 10, bg= "#794ECF", text= "Apply", takefocus= False, command= audiobook_core)
        apply_but.place(x= 196, y= 380)
        player_frame = tk.LabelFrame(main_win, text="Audio controls")
        player_play_button = tk.Button(player_frame, text="Play", command=play_pause_audio)
        player_play_button.pack(side=tk.LEFT, padx=5, pady=8)
        player_stop_button = tk.Button(player_frame, text="Stop", command=stop_audio)
        player_stop_button.pack(side=tk.LEFT, padx=5, pady=8)
        player_volume_label = tk.Label(player_frame, text="Volume")
        player_volume_label.pack(side=tk.LEFT, padx=(10, 2))
        player_volume = ttk.Scale(
            player_frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            command=set_player_volume,
            length=100,
        )
        player_volume.set(100)
        player_volume.pack(side=tk.LEFT, padx=4)
        player_status = tk.Label(player_frame, text="Ready")
        player_status.pack(side=tk.RIGHT, padx=8)
        player_frame.place_forget()
        progress_bar = ttk.Progressbar(main_win, mode="indeterminate", length=240)
        progress_bar.place_forget()
        status_label = tk.Label(main_win, fg= "purple", font= ("jost", 9))
        status_label.place_forget()

        # Label to github repository
        label_git = tk.Label(main_win, text= "Repository of the program:", font= ("jost", 10))
        label_git.place(x= 130, y= 525)

        # Button to repository
        but_git = tk.Button(main_win, width= 10, bg= "#794ECF", fg= "white", text= "Repository", takefocus= False, command= repo_git)
        but_git.place(x= 290, y= 523)


        main_win.mainloop()