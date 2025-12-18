import subprocess
import tempfile
import os
import sys
import logging

logger = logging.getLogger(__name__)

class Sandbox:
    def execute_python_code(self, code: str, timeout: int = 5) -> dict:
        """
        Executes Python code in a sandboxed environment using a subprocess.
        Limits execution time and captures output.
        """
        results = {
            "status": "success",
            "stdout": "",
            "stderr": "",
            "error": None
        }

        # Create a temporary file to write the code
        # Using NamedTemporaryFile ensures it's cleaned up automatically
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py', encoding='utf-8') as tmp_file:
            tmp_file.write(code)
            tmp_file_path = tmp_file.name
        
        try:
            # Use sys.executable to ensure the correct Python interpreter is used
            # This is important if running within a virtual environment
            process = subprocess.run(
                [sys.executable, tmp_file_path],
                capture_output=True,
                text=True, # Decode stdout/stderr as text
                timeout=timeout,
                check=False # Do not raise CalledProcessError for non-zero exit codes
            )
            
            results["stdout"] = process.stdout
            results["stderr"] = process.stderr
            
            if process.returncode != 0:
                results["status"] = "error"
                results["error"] = f"Code exited with non-zero status: {process.returncode}"
                logger.warning(f"Sandbox code exited with error: {process.stderr}")

        except subprocess.TimeoutExpired:
            results["status"] = "timeout"
            results["error"] = f"Code execution timed out after {timeout} seconds."
            logger.warning(f"Sandbox execution timed out.")
        except Exception as e:
            results["status"] = "error"
            results["error"] = f"An unexpected error occurred during execution: {e}"
            logger.error(f"Unexpected error in sandbox: {e}")
        finally:
            # Ensure the temporary file is deleted
            if os.path.exists(tmp_file_path):
                os.remove(tmp_file_path)
                logger.info(f"Cleaned up temporary sandbox file: {tmp_file_path}")

        return results

