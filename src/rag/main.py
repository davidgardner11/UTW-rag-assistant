from __future__ import annotations

import sys

import anthropic
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

from rag.document_loader import load_all_documents
from rag.pipeline import RAGPipeline

console = Console()


def _render_welcome(doc_names: list[str]) -> None:
    names = ", ".join(doc_names)
    console.print(
        Panel(
            f"[bold]Spacely Sprockets Knowledge Assistant[/bold]\n"
            f"{len(doc_names)} documents loaded: {names}",
            border_style="blue",
        )
    )
    console.print()


def _render_pre_analysis(result) -> None:
    lines: list[str] = []
    lines.append(f"[bold]Core Need:[/bold] {result.plan.core_need}")
    lines.append("")

    if result.plan.relevant_documents:
        lines.append("[bold]Relevant Documents:[/bold]")
        for rd in result.plan.relevant_documents:
            ref = rd.get("ref_name", "?")
            why = rd.get("why", "")
            extract = rd.get("extract", "")
            lines.append(f"  [cyan][{ref}][/cyan] {why}")
            lines.append(f"    [dim]Extract: {extract}[/dim]")
    else:
        lines.append("[yellow]No documents identified as directly relevant.[/yellow]")

    console.print(Panel("\n".join(lines), title="Pre-Analysis", border_style="dim"))


def _render_relevance(result) -> None:
    lines: list[str] = []
    max_bar = 20
    for sd in result.scored_docs:
        bar_len = int(sd.score * max_bar)
        bar = "\u2588" * bar_len + "\u2591" * (max_bar - bar_len)
        lines.append(f"  [cyan]{sd.document.ref_name:<10}[/cyan] {bar}  {sd.score:.2f}")

    console.print(
        Panel("\n".join(lines), title="Document Relevance", border_style="dim")
    )


def _render_answer(result) -> None:
    console.print(Panel(Markdown(result.answer), title="Answer", border_style="green"))


def main() -> None:
    try:
        client = anthropic.Anthropic()
    except anthropic.AuthenticationError:
        console.print("[red]Error: ANTHROPIC_API_KEY not set or invalid.[/red]")
        sys.exit(1)

    console.print()
    documents = load_all_documents()
    doc_names = [f"[cyan]{d.ref_name}[/cyan]" for d in documents]
    _render_welcome(doc_names)

    pipeline = RAGPipeline(client, documents)

    while True:
        try:
            question = Prompt.ask(
                "[bold]Ask a question[/bold] [dim](or 'quit' to exit)[/dim]"
            )
        except (EOFError, KeyboardInterrupt):
            console.print("\nGoodbye!")
            break

        if question.strip().lower() in ("quit", "exit", "q"):
            console.print("Goodbye!")
            break

        if not question.strip():
            continue

        console.print()

        with console.status("[bold blue]Analyzing question...[/bold blue]"):
            try:
                result = pipeline.run(question)
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
                console.print()
                continue

        _render_pre_analysis(result)
        console.print()
        _render_relevance(result)
        console.print()
        _render_answer(result)
        console.print()


if __name__ == "__main__":
    main()
