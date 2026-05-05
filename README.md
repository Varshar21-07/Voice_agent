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

## Deployment

### 1. Local Deployment (Recommended for Voice)

This is the best way to use the assistant on macOS with full voice support.

1.  **Backend**:
    ```bash
    cd backend
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python app.py
    ```
2.  **Frontend**:
    ```bash
    cd frontend
    npm install
    npm run dev
    ```
3.  **Local LLM**: Ensure Ollama is running (`ollama serve`).

### 2. Docker Deployment (Containerized Web Version)

Best for testing the web interface in a consistent environment.

1.  Start the services:
    ```bash
    docker-compose up --build
    ```
2.  Access the app:
    - Frontend: `http://localhost`
    - Backend API: `http://localhost:5000`

> [!NOTE]
> When running in Docker, the assistant still connects to your local Ollama instance via `host.docker.internal`. Voice input/output (microphone/`say`) is limited inside containers without additional configuration.

### 3. Cloud Deployment (Notes)

You can deploy the backend to platforms like **Render** or **Railway**, and the frontend to **Vercel** or **Netlify**.

- **Backend**: Use the `backend/Dockerfile`. You will need to set `LLM_PROVIDER` to `anthropic` and provide an `ANTHROPIC_API_KEY`.
- **Frontend**: Connect to your deployed backend URL by updating the API endpoint in the frontend code.
- **Limitation**: Cloud environments do not have access to your local microphone or macOS `say` command. Use webchat mode in cloud deployments.

## Project Structure

- `backend/` - Flask API and AI logic
- `frontend/` - React/Vite web interface
- `config.py` - CLI configuration
- `voice_input.py` - CLI Voice capture
- `ai_processor.py` - Core AI processing
- `voice_output.py` - CLI Voice output
- `cli.py` - Terminal interface
- `main.py` - CLI application entry point