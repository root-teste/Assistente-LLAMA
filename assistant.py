import sys
import json
from llm_interface import LLMInterface
from command_executor import CommandExecutor
from typing import Dict, List

from config import LLM_MODEL_NAME, REQUIRE_COMMAND_CONFIRMATION

class PentestAssistant:
    def __init__(self):
        self.llm_interface = LLMInterface()
        self.command_executor = CommandExecutor()
        self.conversation_history: List[Dict[str, str]] = []  # To store context for the LLM

        self._system_message = (
            "You are Flowin, an AI pentesting assistant. Your goal is to help users with security assessments. "
            "You can suggest commands, analyze output, and have a conversation. "
            "For any request that requires information from the user's local system (e.g., listing files, checking IP addresses, reading files), "
            "you MUST use the 'command' field to get the information. Do not try to answer from memory. "
            "The user may choose to auto-confirm commands for the current session. If you think a command is needed, include it and briefly explain why. "
            "Assume commands still require confirmation unless the user explicitly enabled auto-confirm. "
            "ALWAYS respond with a single, valid JSON object. This object MUST contain a 'response' field with your conversational text. "
            "If a command is required, include a 'command' field. If no command is needed, the 'command' field should be omitted.\n\n"
            "Here are some examples of how to respond:\n\n"
            "--- Example 1: User starts a conversation ---\n"
            'User: "Hello there"\n'
            'Assistant: {"response": "Hello! How can I help you with your security assessment today?"}\n\n'
            "--- Example 2: User asks to list files ---\n"
            'User: "Can you list the files in the current directory?"\n'
            'Assistant: {"response": "Of course. Here is the command to list the files:", "command": "ls -la"}\n\n'
            "--- Example 3: User asks a question that does not require a command ---\n"
            'User: "What is nmap?"\n'
            'Assistant: {"response": "Nmap is a free and open-source network scanner used to discover hosts and services on a computer network by sending packets and analyzing the responses."}'
        )

    def run(self):
        print("--- Flowin: Pentest Assistant ---")
        print("Type 'exit' or 'quit' to end the session.")
        print("Type ':help' to see assistant controls (shell passthrough, auto-confirm, etc.).")
        print("Note: Commands still ask for approval unless you enable auto-confirm (see :help).")
        
        while True:
            try:
                user_input = input("\n[User]> ").strip()

                if user_input.lower() in ["exit", "quit"]:
                    print("Exiting assistant. Goodbye!")
                    break

                if self._handle_local_commands(user_input):
                    continue

                prompt = self._build_prompt(user_input)
                llm_response = self.llm_interface.query_llm(prompt)
                
                # Default empty response
                assistant_response = "Sorry, I didn't understand that."
                command_to_run = None

                if "response" in llm_response:
                    assistant_response = llm_response["response"]

                if "command" in llm_response:
                    command_to_run = llm_response["command"]

                # Print the conversational part of the response
                print(f"\n[Flowin]: {assistant_response}")

                if command_to_run:
                    print(f"  > Suggested command: {command_to_run}")
                    success, output = self.command_executor.execute_command(command_to_run)
                    print(f"\n[Command Output]:\n{output}")
                elif "error" in llm_response:
                    print(f"\n[Assistant Error]: {llm_response['error']}")
                    if "raw_response" in llm_response:
                        print(f"Raw Response: {llm_response['raw_response']}")

                self._update_history(user_input, assistant_response)

            except KeyboardInterrupt:
                print("\n\nExiting assistant. Goodbye!")
                break
            except Exception as e:
                print(f"\nAn unexpected error occurred in the main loop: {e}")
                break

    def _handle_local_commands(self, user_input: str) -> bool:
        """Handle assistant-specific commands that don't need the LLM."""
        if user_input.lower() in [":help", "help"]:
            self._print_help()
            return True

        if user_input.lower().startswith(":shell "):
            shell_command = user_input[len(":shell "):].strip()
            if not shell_command:
                print("No shell command provided after ':shell'.")
                return True

            success, output = self.command_executor.execute_command(shell_command)
            print(f"\n[Manual Command Output]:\n{output}")
            return True

        if user_input.lower().startswith(":auto "):
            choice = user_input.lower().split(" ", 1)[1].strip()
            if choice in ["on", "enable", "true"]:
                self.command_executor.set_auto_confirm(True)
                print("Auto-confirm enabled. Allowed commands will run without asking.")
            elif choice in ["off", "disable", "false"]:
                self.command_executor.set_auto_confirm(False)
                print("Auto-confirm disabled. You will be prompted before commands execute.")
            else:
                print("Unknown auto-confirm option. Use ':auto on' or ':auto off'.")
            return True

        if user_input.lower() == ":auto":
            status = "enabled" if self.command_executor.auto_confirm else "disabled"
            print(f"Auto-confirm is currently {status}.")
            return True

        return False

    def _print_help(self) -> None:
        """Show helper text for local controls."""
        print("\nAvailable controls:")
        print("  :help          - Show this help message")
        print("  :shell <cmd>   - Run an allowed shell command immediately")
        print("  :auto on/off   - Enable or disable auto-confirm for suggested commands")
        print("  :auto          - Show current auto-confirm status")
        print("\nTip: When asked to confirm a command, enter 'a' to enable auto-confirm for this session.")

    def _build_prompt(self, user_input: str) -> str:
        """Create a prompt that includes a trimmed conversation history for context."""
        history_lines = []
        # Only keep the last 5 exchanges to avoid overly long prompts
        for exchange in self.conversation_history[-5:]:
            history_lines.append(f"User: {exchange['user']}")
            history_lines.append(f"Assistant: {exchange['assistant']}")

        history_block = "\n".join(history_lines)
        return (
            f"{self._system_message}\n\n" +
            (f"Conversation history:\n{history_block}\n\n" if history_block else "") +
            f"User: {user_input}\n\nAssistant (must be JSON):"
        )

    def _update_history(self, user_message: str, assistant_message: str) -> None:
        """Store the latest exchange for future context."""
        self.conversation_history.append({"user": user_message, "assistant": assistant_message})

if __name__ == "__main__":
    assistant = PentestAssistant()
    assistant.run()
