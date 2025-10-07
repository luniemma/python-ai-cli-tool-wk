# Python AI CLI Tool — `oacli`

A minimal, well-structured Python CLI that talks to a **locally installed [Ollama](https://ollama.com/)** instance.

## Features

- `oacli list` — list locally available Ollama models
- `oacli run "your prompt"` — send a prompt to a selected model and **stream** the response
- Sensible defaults, clear errors, and helpful `--help` text
- Small, modular codebase that is easy to extend

> Requires an Ollama daemon listening on `http://localhost:11434`. Download from https://ollama.com and ensure it is running (`ollama serve`).

---

## Quickstart

```bash
# 1) (Optional) create a venv
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2) Install
pip install -U pip
pip install -e .

# 3) Verify
oacli --help
```

### List models

```bash
oacli list
```

Example output:

```
ID                          NAME           SIZE     MODIFIED
llama3.1:8b                 llama3.1:8b    4.7 GB   2025-07-01
mistral:7b-instruct-q4_K_M  mistral:7b…    4.1 GB   2025-06-20
```

### Run a prompt

```bash
oacli run "Write a haiku about Kubernetes" --model llama3.1:8b
```

Stream from stdin:

```bash
echo "Explain etcd in one paragraph" | oacli run -
```

Tweak generation parameters:

```bash
oacli run "list 3 kubectl tips"   --model llama3.1:8b   --temperature 0.2   --system "You are a concise SRE assistant."
```

### Configuration

- `--base-url` — override Ollama endpoint (default: `http://localhost:11434`)
- `--model` — pick a model; default can be set via env `OACLI_DEFAULT_MODEL`
- `--timeout` — HTTP timeout in seconds (default 60)

### Troubleshooting

- **Connection refused / timed out** — ensure Ollama is running:
  ```bash
  ollama serve     # in a separate terminal
  ```
- **No models listed** — pull one:
  ```bash
  ollama pull llama3.1:8b
  ```

---

## Development

```bash
# Run the CLI without installing
python -m oacli.cli --help

# Lint (optional)
python -m pip install ruff
ruff src
```

### Tests (optional)

```bash
python -m pip install pytest
pytest -q
```

---

## BONUS

See [`BONUS.md`](BONUS.md) for how this tool can be useful in **Kubernetes diagnostics** and a brief simulated CLI session.
