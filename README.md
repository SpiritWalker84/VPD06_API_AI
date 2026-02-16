# CLI Application for AI Models

Modular CLI application for interacting with Anthropic and OpenAI APIs via proxy with conversation context management and extended thinking support.

## Architecture

The application follows object-oriented design principles with modular structure:

- **Settings** (`config/settings.py`) - Configuration management from environment variables
- **APIClient** (`src/api/client.py`) - Unified client for Anthropic and OpenAI APIs with thinking blocks support
- **ContextManager** (`src/context/manager.py`) - Conversation history management (load/save)
- **CLIInterface** (`src/cli/interface.py`) - Interactive CLI interface with thinking blocks display

## Project Structure

```
VPD06/
├── config/              # Configuration module
│   ├── __init__.py
│   └── settings.py      # Settings class for .env management
├── src/                 # Application code
│   ├── api/             # API module
│   │   ├── __init__.py
│   │   └── client.py    # APIClient class
│   ├── context/         # Context management module
│   │   ├── __init__.py
│   │   └── manager.py   # ContextManager class
│   └── cli/             # CLI interface module
│       ├── __init__.py
│       └── interface.py # CLIInterface class
├── main.py              # Entry point
├── .env.example         # Environment variables example
├── requirements.txt     # Dependencies
└── README.md           # Documentation
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file from `.env.example`:
```bash
copy .env.example .env
```

3. Configure `.env`:
```env
API_KEY=your_api_key
BASE_URL=https://api.proxyapi.ru/anthropic
MODEL=claude-sonnet-4-5-20250929
CONTEXT_FILE=context.json
```

## Usage

Run the application:
```bash
python main.py
```

### Commands

- Enter message to send to AI model
- `help` - Show help
- `model` - Select model
- `clear` - Clear conversation context
- `exit` - Exit application

## Environment Variables

- `API_KEY` (required) - API key for proxy service
- `BASE_URL` (default: `https://api.proxyapi.ru/anthropic`) - API base URL
- `MODEL` (default: `claude-sonnet-4-5-20250929`) - Model name
- `CONTEXT_FILE` (default: `context.json`) - Context storage file

## Supported Models

- `claude-sonnet-4-5-20250929` (Anthropic, extended thinking)
- `gpt-5.2-chat-latest` (OpenAI)

## Features

- Modular architecture
- Object-oriented design
- Automatic context persistence
- Extended thinking blocks support for Claude Sonnet 4.5
- Multi-provider support (Anthropic/OpenAI)
- Model selection menu

## License

MIT
