
import subprocess
import sys

def test_help():
    result = subprocess.run([sys.executable, "-m", "oacli.cli", "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "Tiny CLI for interacting with a local Ollama instance." in result.stdout

