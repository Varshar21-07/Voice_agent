# Voice AI Assistant

A CLI-based voice assistant that captures voice input, processes it with AI, and responds with synthesized speech.

## Features

- **Voice Input**: Microphone capture with Google Speech Recognition (free)
- **AI Processing**: Ollama (free local LLM) or Claude (paid)
- **Voice Output**: macOS `say` command (free, built-in)
- **Interactive CLI**: Rich-based terminal interface with real-time status

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. (For free LLM) Install Ollama:
   ```bash
   brew install ollama
   ollama serve
   ollama pull llama3.2
   ```

3. Run the assistant:
   ```bash
   python main.py
   ```

## Configuration

Edit `.env` to choose your provider:

| Provider | Cost | Setup |
|----------|------|-------|
| `ollama` | Free | Install Ollama locally |
| `anthropic` | Paid | Add ANTHROPIC_API_KEY |

### TTS Voices

List available macOS voices:
```bash
say -v "?"
```

Default voice is "Alex". Change in `main.py` or `voice_output.py`.

## Usage

Run the assistant:
```bash
python main.py
```

### Commands

- `voice` - Start voice conversation
- `type` - Type your message
- `history` - Show conversation history
- `clear` - Clear conversation history
- `exit` - Exit the application

## Project Structure

- `config.py` - Configuration
- `voice_input.py` - Voice capture and speech-to-text
- `ai_processor.py` - LLM processing (Ollama/Claude)
- `voice_output.py` - Text-to-speech output (macOS say)
- `cli.py` - Terminal interface
- `main.py` - Main application entry point