
from __future__ import annotations

import os
import sys
from datetime import datetime

import click
from rich.console import Console
from rich.table import Table
from rich.traceback import install as rich_traceback

from .ollama_client import OllamaClient, OllamaError, DEFAULT_BASE_URL

rich_traceback(show_locals=False)
console = Console()

DEFAULT_MODEL = os.getenv("OACLI_DEFAULT_MODEL", "llama3.1:8b")


@click.group(context_settings=dict(help_option_names=["-h", "--help"]))
@click.option(
    "--base-url",
    default=DEFAULT_BASE_URL,
    show_default=True,
    help="Ollama base URL (e.g., http://localhost:11434)",
)
@click.option(
    "--timeout",
    type=int,
    default=60,
    show_default=True,
    help="HTTP timeout in seconds",
)
@click.pass_context
def cli(ctx: click.Context, base_url: str, timeout: int):
    """Tiny CLI for interacting with a local Ollama instance."""
    ctx.ensure_object(dict)
    ctx.obj["client"] = OllamaClient(base_url=base_url, timeout=timeout)


@cli.command("list")
@click.pass_context
def list_models(ctx: click.Context):
    """List available Ollama models."""
    client: OllamaClient = ctx.obj["client"]
    try:
        models = client.list_models()
    except OllamaError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(2)

    if not models:
        console.print("[yellow]No models found.[/yellow] Use `ollama pull <model>` to download one.")
        return

    table = Table(title="Ollama Models")
    table.add_column("ID", overflow="fold")
    table.add_column("NAME", overflow="fold")
    table.add_column("SIZE", justify="right")
    table.add_column("MODIFIED")

    for m in models:
        name = m.get("name", "")
        size = m.get("size", 0)
        size_gb = f"{(int(size) / (1024**3)):.1f} GB" if isinstance(size, int) else str(size)
        modified = m.get("modified_at", "") or ""
        if modified:
            try:
                ts = datetime.fromisoformat(modified.replace("Z", "+00:00"))
                modified = ts.strftime("%Y-%m-%d %H:%M")
            except Exception:
                pass

        table.add_row(name, name, size_gb, modified)

    console.print(table)


@cli.command("run")
@click.argument("prompt", required=True)
@click.option("--model", default=DEFAULT_MODEL, show_default=True, help="Model name/tag to use")
@click.option("--system", default=None, help="System/instruction prompt")
@click.option("--temperature", type=float, default=None, help="Sampling temperature")
@click.option("--no-stream", is_flag=True, help="(Reserved) Disable streaming output")
@click.pass_context
def run_prompt(ctx: click.Context, prompt: str, model: str, system: str | None, temperature: float | None, no_stream: bool):
    """
    Send PROMPT to a model and stream the response.

    Use '-' as PROMPT to read from stdin.
    """
    client: OllamaClient = ctx.obj["client"]

    if prompt == "-":
        prompt = sys.stdin.read()

    try:
        for chunk in client.generate_stream(
            model=model,
            prompt=prompt,
            system=system,
            temperature=temperature,
        ):
            click.echo(chunk, nl=False)
        click.echo()  # final newline
    except OllamaError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(2)


def main():
    cli(prog_name="oacli")


if __name__ == "__main__":
    main()

