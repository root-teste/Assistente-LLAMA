# Flowin Pentest Assistant

This project aims to create an AI-powered pentesting assistant that leverages a Large Language Model (LLM) like Llama to generate, validate, and execute commands for security assessments. The assistant acts as an orchestrator, receiving user input, consulting the LLM for strategic guidance and command suggestions, executing those commands safely, and providing feedback.

## Features

-   **LLM Integration**: Seamlessly communicates with a Llama/Ollama model for intelligent decision-making and command generation.
-   **Safe Command Execution**: Implements a robust command execution mechanism with validation and optional confirmation/auto-confirm to prevent malicious or accidental system compromise.
-   **Shell Passthrough**: Provides local commands like `:shell` for direct interaction with the allowed command set without LLM involvement.
-   **Orchestration**: Manages the flow of interaction, from user input to LLM processing, command execution, and result feedback.
-   **Modular Design**: Structured into clear modules for LLM interaction, command handling, and core assistant logic.

## Getting Started

### Prerequisites

-   Python 3.8+
-   `requests` library (for API communication)
-   An LLM server (e.g., [Ollama](https://ollama.com/) running a Llama model, or a locally hosted Llama instance) accessible via HTTP.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/flowin-pentest-assistant.git
    cd flowin-pentest-assistant
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```
3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Configuration

Copy `config.py.example` to `config.py` and adjust the settings:

```bash
cp config.py.example config.py
# Open config.py and edit
```

Ensure `LLM_API_URL` points to your running Llama/Ollama instance.

### Running the Assistant

```bash
python assistant.py [your_initial_command_or_query]
```

While running, you can use Flowin's built-in controls to streamline the workflow:

- `:help` – list available controls.
- `:shell <cmd>` – run an allowed command immediately, bypassing the LLM.
- `:auto on/off` – enable or disable auto-confirmation for LLM-suggested commands.
- `:auto` – check whether auto-confirm is currently enabled.

When a suggested command requires confirmation, you can press `a` instead of `y` to enable auto-confirm for the rest of the session (commands will run without additional prompts).

## Project Structure

```
.
├── assistant.py            # Main orchestration logic
├── config.py               # Configuration settings (LLM API, safety, etc.)
├── llm_interface.py        # Handles communication with the LLM
├── command_executor.py     # Manages safe execution of system commands
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
└── .gitignore              # Files/directories to ignore in Git
```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## License

This project is licensed under the MIT License.