import sounddevice as sd
import wavio
import numpy as np
import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import webbrowser
import pyjokes
import time
import requests
import threading

# -----------------------------------------------------------
# Initialize speech engine
# -----------------------------------------------------------
listener = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[0].id)  # Choose voice (0 for male, 1 for female if available)

def talk(text):
    """Speak text aloud."""
    print("🧠 Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# -----------------------------------------------------------
# Record audio using sounddevice (no PyAudio needed)
# -----------------------------------------------------------
def record_audio(duration=5, fs=44100, filename="input.wav"):
    """Record audio from default microphone and save to a WAV file."""
    print("🎙️ Recording... Speak now.")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()
    wavio.write(filename, audio, fs, sampwidth=2)
    print("✅ Done recording.")
    return filename

def take_command():
    """Record and recognize voice command using SoundDevice + Google Speech."""
    try:
        filename = record_audio()
        recognizer = sr.Recognizer()
        with sr.AudioFile(filename) as source:
            audio_data = recognizer.record(source)
            command = recognizer.recognize_google(audio_data).lower()
            print(f"🗣️ You said: {command}")
            if "jarvis" in command:
                command = command.replace("jarvis", "").strip()
            return command
    except sr.UnknownValueError:
        print("❓ Could not understand audio.")
    except sr.RequestError:
        print("⚠️ Speech recognition service unavailable.")
    except Exception as e:
        print("⚠️ Error:", e)
    return ""

# -----------------------------------------------------------
# Advanced features
# -----------------------------------------------------------
def tell_news():
    """Fetch and speak latest news headlines."""
    api_key = "pub_448e5a9a61bf416199fad2b078a943ec"  # Replace with your own key
    url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
    try:
        response = requests.get(url)
        news_data = response.json()
        articles = news_data.get("articles", [])[:3]
        if articles:
            talk("Here are the latest news headlines:")
            for article in articles:
                talk(article["title"])
        else:
            talk("Sorry, I couldn't fetch the news right now.")
    except Exception:
        talk("Sorry, there was an error getting the news.")

def tell_jokes(number=3, category=None, delay=2):
    """Tell multiple jokes."""
    for _ in range(number):
        joke = pyjokes.get_joke(category=category) if category else pyjokes.get_joke()
        talk(joke)
        time.sleep(delay)

current_song = None
youtube_open = False

def play_song(song_name):
    global current_song
    current_song = song_name
    talk(f"Playing {song_name}")
    threading.Thread(target=pywhatkit.playonyt, args=(song_name,)).start()

def change_song(new_song):
    global current_song
    if current_song:
        talk(f"Changing song from {current_song} to {new_song}")
    play_song(new_song)

def exit_song():
    talk("Exiting song (please close the YouTube tab manually if needed).")

def open_youtube():
    global youtube_open
    youtube_open = True
    talk("Opening YouTube")
    webbrowser.open("https://www.youtube.com")

def exit_youtube():
    global youtube_open
    if youtube_open:
        talk("Exiting YouTube (please close the tab manually if needed)")
        youtube_open = False
    else:
        talk("YouTube is not open")

# -----------------------------------------------------------
# Execute Jarvis commands
# -----------------------------------------------------------
def run_jarvis():
    command = take_command()
    if not command:
        return False

    print(f"👉 Command: {command}")

    if "play" in command:
        song = command.replace("play", "").strip()
        play_song(song)

    elif "change song" in command:
        song = command.replace("change song to", "").strip()
        change_song(song)

    elif "time" in command:
        time_now = datetime.datetime.now().strftime("%I:%M %p")
        talk("Current time is " + time_now)

    elif "who is" in command:
        person = command.replace("who is", "").strip()
        try:
            info = wikipedia.summary(person, 1)
            talk(info)
        except Exception:
            talk("Sorry, I couldn't find information on that person.")

    elif "date" in command:
        talk("Sorry, I have a headache.")

    elif "are you single" in command:
        talk("I am in a relationship with WiFi.")

    elif "joke" in command:
        tell_jokes()

    elif "programming joke" in command:
        tell_jokes(3, category="programming")

    elif "news" in command:
        tell_news()

    elif "open youtube" in command:
        open_youtube()

    elif "exit youtube" in command or "stop youtube" in command:
        exit_youtube()

    elif "exit song" in command or "stop song" in command:
        exit_song()

    elif "open google" in command:
        webbrowser.open("https://www.google.com")

    elif "open stackoverflow" in command:
        webbrowser.open("https://stackoverflow.com")

    elif any(word in command for word in ["stop", "exit", "quit", "goodbye", "bye"]):
        talk("Goodbye!")
        return True

    else:
        talk("I did not catch that. Please say the command again.")

    return False

# -----------------------------------------------------------
# Main loop
# -----------------------------------------------------------
if __name__ == "__main__":
    print("🚀 Jarvis is ready! Say 'Jarvis' followed by your command.")
    talk("Jarvis is ready! Say 'Jarvis' followed by your command.")
    while True:
        stop_program = run_jarvis()
        if stop_program:
            break
        time.sleep(1)
