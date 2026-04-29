import subprocess
import os


class VoiceOutput:
    def __init__(self, voice="Alex"):
        self.voice = voice

    def speak(self, text):
        temp_file = "/tmp/voice_response.wav"
        subprocess.run(["say", "-o", temp_file, "-v", self.voice, text])
        return temp_file

    def play_audio(self, audio_file):
        subprocess.run(["afplay", audio_file])

    def list_voices(self):
        result = subprocess.run(["say", "-v", "?"], capture_output=True, text=True)
        return result.stdout