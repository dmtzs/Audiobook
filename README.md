<p align="center">
  <img width="200" src="https://github.com/dmtzs/Audiobook/blob/master/abimg.png" alt="logo">
  <h1 align="center" style="margin: 0 auto 0 auto;">Audiobook</h1>
  <h5 align="center" style="margin: 0 auto 0 auto;">PDF and TXT audio book with python</h5>
</p>

<p align="center">
    <img src="https://img.shields.io/github/last-commit/dmtzs/Audiobook">
    <img src="https://img.shields.io/github/issues/dmtzs/Audiobook?label=issues">
    <img src="https://img.shields.io/github/stars/dmtzs/Audiobook?color=purple&">
    <img alt="GitHub top language" src="https://img.shields.io/github/languages/top/dmtzs/Audiobook?color=purple">
</p>

<p align="center">
  <img src="https://img.shields.io/github/languages/code-size/dmtzs/Audiobook?color=purple">
  <img alt="GitHub repo size" src="https://img.shields.io/github/repo-size/dmtzs/Audiobook?color=purple">
  <img alt="Lines of code" src="https://img.shields.io/tokei/lines/github/dmtzs/Audiobook?color=purple&label=total%20lines%20in%20repo">
  <img alt="GitHub language count" src="https://img.shields.io/github/languages/count/dmtzs/Audiobook?color=purple">
  <img alt="Pylint" src="https://github.com/dmtzs/Audiobook/actions/workflows/pylint.yml/badge.svg?logo=github">
</p>

## The project
This is an desktop application in which we can read a PDF and TXT files and transform the text of these files into 
a voice that will read you all the PDF as a audiobook so if you have a tale or something like that 
it can be readed with this program.

## Installation, libraries and considerations
- For installation and running from source, Python 3.9 or newer is required.
- The interface uses CustomTkinter 6.0.0 with a dark appearance.
- Choose `Spanish (Mexico)` or `English (US)` as the spoken voice in the app. When you press `Apply`, the app automatically downloads the selected Piper voice on first use (requires an internet connection) and saves it under `~/.audiobook/voices`. After a successful conversion, it removes the other voice downloaded by the app. Voice model licenses differ; review the model card before redistribution.
- Piper is GPL-3.0-or-later; review its terms before distributing the application.
- Audio is saved as WAV to use Piper's native output without adding FFmpeg.
- Run the next commands in order to install all libraries and run the code if you prefer to clone the repository:
<br>

In windows
```
pip install -r requirements.txt
```
```
python tk_audiolib.py
```
In linux
```
pip3 install -r requirements.txt
```
```
python3 tk_audiolib.py
```
- For creating the executable file in windows you need to execute the next command:
<br>

In linux
```
pyinstaller --noconfirm --onefile --windowed --add-data "./Audiolib.ico:." --collect-all customtkinter --collect-all pygame --collect-all piper_tts --collect-all onnxruntime --name "AudioLibro" --icon "./Audiolib.ico" "./tk_audiolib.py"
```
In windows
```
pyinstaller --noconfirm --onefile --windowed --add-data "./Audiolib.ico;." --collect-all customtkinter --collect-all pygame --collect-all piper_tts --collect-all onnxruntime --name "AudioLibro" --icon "./Audiolib.ico" "./tk_audiolib.py"
```
- If you dont want to use code and install anything then you might be interested in downloading directly the exe file by [clicking here](https://github.com/dmtzs/Audiobook/releases) and 
then just run the program after unziping the file.
- For Piper's Python API [see the documentation](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md).
- You can use whatever PDF and TXT file for using this application but the file should contain text only.
- `Save only` saves WAV with progress. `Play` creates temporary WAV audio and shows in-app play/pause, stop and volume controls without a progress bar.

## Languages supported
This refers to the language of the file
* Spanish
* English

## Documentation
The documentation is still in development but the link will be here.

# Enjoying this Audiobook app? Consider a donation!!
This project is an opensource and free project. That doesn't mean we don't need any money.

Please consider a donation to help us cover the ongoing costs like keep improving the code. If we receive enough donations we might even be able to free up some working hours and spend some extra time improving the platform core and adding more functionalities.

To donate, please follow this [link](https://ceneka.net/dmtzs).
