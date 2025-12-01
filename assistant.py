import sys
import json
from llm_interface import LLMInterface
from command_executor import CommandExecutor
from config import LLM_MODEL_NAME, REQUIRE_COMMAND_CONFIRMATION

class PentestAssistant:
    def __init__(self):
        self.llm_interface = LLMInterface()
        self.command_executor = CommandExecutor()
        self.conversation_history = [] # To store context for the LLM

        self._system_message = (
            f"You are an AI pentesting assistant. Your goal is to help the user perform security assessments. "
            f"You can suggest commands to execute, analyze output, and propose next steps. "
            f"When you suggest a command, respond ONLY with a JSON object containing a 'command' field (the exact command to run) "
            f"and a 'requires_confirmation' field (True/False)."
        )

    def run(self):
        print("Starting Pentest Assistant...")
        # TODO: Implement the main loop for the assistant
        pass

if __name__ == "__main__":
    assistant = PentestAssistant()
    assistant.run()