import subprocess
import shlex
import sys
from typing import Tuple, Optional
from config import ALLOWED_COMMANDS, COMMAND_TIMEOUT, REQUIRE_COMMAND_CONFIRMATION

class CommandExecutor:
    def __init__(self, allowed_commands: list = ALLOWED_COMMANDS,
                 timeout: int = COMMAND_TIMEOUT,
                 require_confirmation: bool = REQUIRE_COMMAND_CONFIRMATION):
        self.allowed_commands = set(allowed_commands)
        self.timeout = timeout
        self.require_confirmation = require_confirmation
        self.auto_confirm = False

    def set_auto_confirm(self, enabled: bool) -> None:
        """Toggle automatic command approval for the current session."""
        self.auto_confirm = enabled

    def _validate_command(self, command: str) -> bool:
        """
        Validates if the base command is in the allowed list.
        """
        # Split the command into parts to get the base command
        parts = shlex.split(command)
        if not parts:
            return False
        
        base_command = parts[0]
        if base_command not in self.allowed_commands:
            print(f"Error: Command '{base_command}' is not in the allowed list.", file=sys.stderr)
            return False
        return True

    def execute_command(self, command: str) -> Tuple[bool, str]:
        """
        Executes a shell command after validation and optional user confirmation.
        Returns a tuple: (success: bool, output: str)
        """
        if not self._validate_command(command):
            return False, f"Command '{command}' validation failed."

        should_confirm = self.require_confirmation and not self.auto_confirm

        if should_confirm:
            user_input = input(
                "Execute command: '{command}'? (y/N, 'a' = always allow this session): "
            ).strip().lower()
            if user_input == 'a':
                self.set_auto_confirm(True)
                print("Auto-confirm enabled for this session. Future commands will run without prompting.")
            elif user_input != 'y':
                return False, "Command execution cancelled by user."

        try:
            print(f"Executing: {command}")
            # Use shlex.split to correctly handle commands with spaces in arguments
            # shell=True is generally discouraged due to security risks, but sometimes necessary.
            # For this context, we are doing our own validation and expect single commands.
            # If complex pipelines are needed, it needs more robust parsing.
            process = subprocess.run(
                shlex.split(command),
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=True # Raises CalledProcessError for non-zero exit codes
            )
            return True, process.stdout.strip()
        except FileNotFoundError:
            return False, f"Error: Command '{shlex.split(command)[0]}' not found. Is it installed and in PATH?"
        except subprocess.CalledProcessError as e:
            return False, f"Command failed with exit code {e.returncode}:\nStdout: {e.stdout.strip()}\nStderr: {e.stderr.strip()}"
        except subprocess.TimeoutExpired:
            return False, f"Command timed out after {self.timeout} seconds."
        except Exception as e:
            return False, f"An unexpected error occurred during command execution: {e}"

if __name__ == "__main__":
    # Example Usage:
    executor = CommandExecutor(require_confirmation=True)
    
    print("\n--- Testing allowed command (ls -l) ---")
    success, output = executor.execute_command("ls -l")
    print(f"Success: {success}\nOutput:\n{output}")

    print("\n--- Testing allowed command with arguments (echo 'Hello World') ---")
    # Add 'echo' to ALLOWED_COMMANDS in config.py for this to pass
    executor_with_echo = CommandExecutor(allowed_commands=["ls", "echo"], require_confirmation=True)
    success, output = executor_with_echo.execute_command("echo 'Hello World'")
    print(f"Success: {success}\nOutput:\n{output}")
    
    print("\n--- Testing disallowed command (rm -rf /tmp/test) ---")
    success, output = executor.execute_command("rm -rf /tmp/test")
    print(f"Success: {success}\nOutput:\n{output}")

    print("\n--- Testing non-existent command ---")
    success, output = executor.execute_command("nonexistentcommand")
    print(f"Success: {success}\nOutput:\n{output}")
    
    # You might need to adjust ALLOWED_COMMANDS in config.py for some tests to pass.
    # For a real scenario, ALWAYS be cautious with commands.
