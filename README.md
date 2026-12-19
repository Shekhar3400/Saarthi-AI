# Saarthi AI | An offline companion for older adults

Saarthi pairs a local language model with everyday tools that work independently of the model. Ask for a story, listen to a reply, save a note or track changes in daily check-in times.

**Windows x64 · Python · Tkinter · llama.cpp · Qwen2.5 0.5B Instruct**

## Quick start

Install Python 3.10 or later with Tkinter and add Python to PATH. Download this repository and extract it. In the extracted directory, run the following commands in PowerShell.

```powershell
python setup.py
python -m unittest test_saarthi
python app.py
```

Setup downloads about 520 MB once and checks both SHA-256 hashes before use. No GPU required. For subsequent launches use the shortcut below.

## Using Saarthi
Double-click Start Saarthi.cmd. Keep this folder together. Python 3.10 with Tk and Windows PowerShell are used. No pip installation or API key needed. The downloaded llama.cpp CPU runtime b13494 starts on a random loopback port protected by a fresh key. Closing the app stops it after generation. No cloud chat. Read aloud uses Windows System.Speech. English is the tested language.

Try "Tell me a short story", "What time is it?" or "What are my notes?" Use the buttons to set a one-time local reminder or save a note. Saved items allows removal. Overdue reminders appear on next launch. Keep the PC awake and the app running for timely reminders. No guaranteed alerts. Daily check-ins compare your first check-in to the previous 30 recorded days (minimum seven) using a median and median absolute deviation threshold. This does not monitor inactivity or automatically contact anyone.

Chat uses one previous exchange. Clear chat resets that context. Notes, reminders and check-in times are stored unencrypted in personal.json beside the app. Do not share this file. To reset, close the app and remove that file. Avoid confidential information. Text matching flags some common scam, health and urgent phrases in English. It can miss risks and trigger on innocent questions. Never rely on this prototype for emergencies, fraud decisions, medical care or medication management. AI answers can be incorrect. There is no microphone, camera, fall detection or caregiver messaging.

Model: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF (Q4_K_M, Apache 2.0)
Runtime: https://github.com/ggml-org/llama.cpp/releases/tag/b13494

