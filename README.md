# Screen AI Assistant

A lightweight desktop assistant for real-time screen capture, VLM-based question recognition, and stealth overlay answers.

## Overview

Screen AI Assistant is a Windows-focused desktop tool designed for fast screenshot-based Q&A workflows.
It can capture the current screen, send the image to an OpenAI-compatible multimodal model, and display the generated answer in a subtle floating overlay.

The app is built for learning, practice, debugging, and screenshot-based question answering workflows.

## Features

- Modern desktop UI built with `customtkinter`
- OpenAI-compatible API configuration
- Fetch available models from the configured endpoint
- Full-screen capture and VLM question recognition
- Stealth overlay window with:
  - answer display
  - copy support
  - manual recapture button
  - follow-up input box
- Global hotkeys
- Silent background capture mode for hotkey-triggered recognition
- Local configuration persistence
- Local screenshot caching for debugging and replay

## Main workflow

1. Configure API URL, API key, and model in the main window
2. Trigger screen capture manually or with a global hotkey
3. The app captures the screen and sends the image to a vision-language model
4. The answer is rendered into a subtle overlay window
5. You can copy the answer or send additional text context

## Current behavior

- Main window is used for configuration and control
- Overlay window is used for displaying answers
- Hotkey capture can run silently in the background
- Saved settings are automatically loaded on next launch

## Configuration storage

The app stores configuration locally at:

```text
%USERPROFILE%/.screen_ai_assistant/config.json
```

Captured screenshots are stored at:

```text
%USERPROFILE%/.screen_ai_assistant/captures/
```

## Requirements

- Windows 10 or Windows 11
- Python 3.10+
- An OpenAI-compatible API endpoint
- A multimodal / VLM model that supports image input

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run from source

From the project root:

```bash
python run.py
```

## Recommended project description for GitHub

**Short description:**

> A lightweight Windows desktop assistant for real-time screen capture, stealth overlay answers, and OpenAI-compatible VLM question recognition.

**Longer description:**

> Screen AI Assistant is a Windows desktop tool that captures on-screen questions, sends screenshots to an OpenAI-compatible vision-language model, and shows answers in a subtle floating overlay. It supports global hotkeys, silent background capture, model discovery, local config persistence, and follow-up Q&A input.

## Deployment and packaging

### Option 1: Run directly with Python

```bash
pip install -r requirements.txt
python run.py
```

### Option 2: Build a standalone Windows executable

Install PyInstaller:

```bash
pip install pyinstaller
```

Recommended build command:

```bash
python -m PyInstaller --noconfirm --clean ScreenAIAssistant.spec
```

Or use the included build script on Windows:

```bat
build_release.bat
```

After building, the executable will be generated in:

```text
dist/ScreenAIAssistant/
```

Main executable:

```text
dist/ScreenAIAssistant/ScreenAIAssistant.exe
```

## Packaging notes

- The generated executable still writes configuration to the user directory, not the install directory
- This avoids permission issues and keeps upgrades simple
- The included `build_release.bat` creates an isolated virtual environment before building
- This is recommended because large Conda environments often pull unrelated packages into PyInstaller builds
- You should test hotkeys and screen capture after packaging on a clean Windows environment

## Suggested future improvements

- Region selection capture
- Tray icon support
- Multi-monitor selection
- OCR-first fast mode
- Markdown answer rendering
- Optional notification after silent background completion
- Better release branding and app icon

## Project structure

```text
run.py
requirements.txt
src/
  main.py
  core/
    api_client.py
    config.py
    hotkeys.py
    screen_capture.py
  ui/
  utils/
```

## Security note

Do not commit real API keys into the repository.
Users should configure their own API endpoint and credentials locally through the app UI.

## License

Choose an open-source license before publishing, such as MIT.
