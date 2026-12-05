"""
AI Translator & Speech Converter — CodeAlpha AI Task 1: Language Translation Tool

A Tkinter GUI that translates text using the Google Translate API
(googletrans), displays the result on screen, speaks it aloud (gTTS),
and copies it to the clipboard.

Run:  python voice2.py
Needs: pip install -r requirements.txt
"""

import os
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from googletrans import Translator
from gtts import gTTS
from playsound import playsound

LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Arabic": "ar",
    "Japanese": "ja",
    "Korean": "ko",
    "Urdu": "ur",
    "Marathi": "mr",
    "Telugu": "te",
    "Tamil": "ta",
}

# Source list also offers auto-detection; target list does not.
SOURCE_LANGUAGES = {"Auto Detect": "auto", **LANGUAGES}

translator = Translator()
translated_text = ""


def set_status(message):
    status_var.set(message)


def translate_text():
    """Send the input text to the translation API and show the result."""
    global translated_text
    text = input_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showwarning("No text", "Please enter some text to translate.")
        return

    src = SOURCE_LANGUAGES[source_var.get()]
    dest = LANGUAGES[target_var.get()]

    if src != "auto" and src == dest:
        messagebox.showinfo(
            "Same language",
            "Source and target languages are the same — nothing to translate.",
        )
        return

    set_status("Translating...")
    root.update_idletasks()

    try:
        result = translator.translate(text, src=src, dest=dest)
        translated_text = result.text
    except Exception as e:  # noqa: BLE001 - show any API/network error to the user
        translated_text = ""
        output_box.config(state=tk.NORMAL)
        output_box.delete("1.0", tk.END)
        output_box.config(state=tk.DISABLED)
        set_status(f"Error: {e}")
        messagebox.showerror("Translation failed", f"Could not translate:\n{e}")
        return

    output_box.config(state=tk.NORMAL)
    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, translated_text)
    output_box.config(state=tk.DISABLED)

    detected = f" (detected: {result.src})" if src == "auto" else ""
    set_status(f"Translated: {source_var.get()} → {target_var.get()}{detected}")
    speak_button.config(state=tk.NORMAL)
    copy_button.config(state=tk.NORMAL)


def _speak_worker(text, lang):
    """Save the speech audio, play it, then delete the temp file."""
    filename = "speech.mp3"
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(filename)
        playsound(filename)
    except Exception as e:  # noqa: BLE001 - report playback errors in the status bar
        set_status(f"Speech error: {e}")
    finally:
        if os.path.exists(filename):
            os.remove(filename)


def speak_text():
    """Speak the translated text aloud without freezing the window."""
    if not translated_text:
        return
    set_status("Speaking...")
    threading.Thread(
        target=_speak_worker,
        args=(translated_text, LANGUAGES[target_var.get()]),
        daemon=True,
    ).start()


def copy_text():
    """Copy the translated text to the clipboard."""
    if not translated_text:
        return
    root.clipboard_clear()
    root.clipboard_append(translated_text)
    set_status("Translated text copied to clipboard.")


def swap_languages():
    """Swap source and target (disabled when source is Auto Detect)."""
    if source_var.get() == "Auto Detect":
        messagebox.showinfo("Can't swap", "Pick a source language first to swap.")
        return
    src, dest = source_var.get(), target_var.get()
    source_var.set(dest)
    target_var.set(src)


def clear_all():
    """Clear input, output and status."""
    global translated_text
    translated_text = ""
    input_box.delete("1.0", tk.END)
    output_box.config(state=tk.NORMAL)
    output_box.delete("1.0", tk.END)
    output_box.config(state=tk.DISABLED)
    speak_button.config(state=tk.DISABLED)
    copy_button.config(state=tk.DISABLED)
    set_status("Ready.")


# ---------------------------------------------------------------- GUI layout
root = tk.Tk()
root.title("AI Translator & Speech Converter")
root.geometry("620x560")
root.resizable(True, True)

main = ttk.Frame(root, padding=12)
main.pack(fill=tk.BOTH, expand=True)

ttk.Label(
    main, text="AI Translator & Speech Converter", font=("Segoe UI", 14, "bold")
).pack(pady=(0, 10))

ttk.Label(main, text="Enter text:").pack(anchor=tk.W)
input_box = scrolledtext.ScrolledText(main, height=5, wrap=tk.WORD, font=("Segoe UI", 11))
input_box.pack(fill=tk.X, pady=(2, 10))

lang_frame = ttk.Frame(main)
lang_frame.pack(fill=tk.X, pady=(0, 10))

ttk.Label(lang_frame, text="From:").pack(side=tk.LEFT)
source_var = tk.StringVar(value="English")
source_menu = ttk.OptionMenu(lang_frame, source_var, "English", *SOURCE_LANGUAGES)
source_menu.pack(side=tk.LEFT, padx=(4, 12))

ttk.Button(lang_frame, text="⇄ Swap", command=swap_languages).pack(side=tk.LEFT)

ttk.Label(lang_frame, text="To:").pack(side=tk.LEFT, padx=(12, 0))
target_var = tk.StringVar(value="Hindi")
target_menu = ttk.OptionMenu(lang_frame, target_var, "Hindi", *LANGUAGES)
target_menu.pack(side=tk.LEFT, padx=(4, 0))

ttk.Button(main, text="Translate", command=translate_text).pack(pady=(0, 10))

ttk.Label(main, text="Translated text:").pack(anchor=tk.W)
output_box = scrolledtext.ScrolledText(
    main, height=5, wrap=tk.WORD, font=("Segoe UI", 11), state=tk.DISABLED
)
output_box.pack(fill=tk.X, pady=(2, 10))

button_frame = ttk.Frame(main)
button_frame.pack(fill=tk.X)

speak_button = ttk.Button(button_frame, text="🔊 Speak", command=speak_text, state=tk.DISABLED)
speak_button.pack(side=tk.LEFT, padx=(0, 6))
copy_button = ttk.Button(button_frame, text="📋 Copy", command=copy_text, state=tk.DISABLED)
copy_button.pack(side=tk.LEFT, padx=(0, 6))
ttk.Button(button_frame, text="Clear", command=clear_all).pack(side=tk.LEFT)

status_var = tk.StringVar(value="Ready.")
ttk.Label(main, textvariable=status_var, foreground="grey").pack(
    anchor=tk.W, pady=(10, 0)
)

root.mainloop()
