from voice_input import VoiceInput
from ai_processor import AIProcessor
from voice_output import VoiceOutput
from cli import CLI
import sys


class VoiceAIAssistant:
    def __init__(self):
        self.cli = CLI()
        self.voice_input = VoiceInput()
        self.ai_processor = AIProcessor()
        self.voice_output = VoiceOutput()

    def run(self):
        self.cli.show_welcome()
        self.cli.show_help()

        while True:
            try:
                command = self.cli.console.input("\n[cyan]Enter command (voice/type/history/clear/exit):[/cyan] ")

                if command.lower() == "voice":
                    self._handle_voice()
                elif command.lower() == "type":
                    self._handle_type()
                elif command.lower() == "history":
                    self.cli.show_conversation()
                elif command.lower() == "clear":
                    self.ai_processor.clear_history()
                    self.cli.console.print("[green]Conversation history cleared.[/green]")
                elif command.lower() == "exit":
                    self.cli.console.print("[cyan]Goodbye![/cyan]")
                    break
                else:
                    self.cli.show_error("Unknown command. Type 'help' for available commands.")

            except KeyboardInterrupt:
                self.cli.console.print("\n[cyan]Interrupted. Type 'exit' to quit.[/cyan]")
            except Exception as e:
                self.cli.show_error(str(e))

    def _handle_voice(self):
        self.cli.show_status("Listening")
        self.cli.show_listening()

        text = self.voice_input.capture_speech(timeout=5, phrase_time_limit=30)

        if not text:
            self.cli.show_error("Could not understand speech. Please try again.")
            return

        self.cli.console.print(f"[green]You:[/green] {text}")
        self.cli.add_message("user", text)
        self.cli.show_status("Processing")
        self.cli.show_processing()

        response = self.ai_processor.process(text)

        self.cli.console.print(f"[blue]Assistant:[/blue] {response}")
        self.cli.add_message("assistant", response)
        self.cli.show_status("Speaking")
        self.cli.show_speaking()

        try:
            audio_file = self.voice_output.speak(response)
            self.voice_output.play_audio(audio_file)
        except Exception as e:
            self.cli.show_error(f"TTS failed: {e}")

        self.cli.show_status("Idle")

    def _handle_type(self):
        text = self.cli.console.input("[green]You:[/green] ")

        if not text.strip():
            return

        self.cli.add_message("user", text)
        self.cli.show_status("Processing")
        self.cli.show_processing()

        response = self.ai_processor.process(text)

        self.cli.console.print(f"[blue]Assistant:[/blue] {response}")
        self.cli.add_message("assistant", response)
        self.cli.show_status("Idle")


def main():
    assistant = VoiceAIAssistant()
    assistant.run()


if __name__ == "__main__":
    main()