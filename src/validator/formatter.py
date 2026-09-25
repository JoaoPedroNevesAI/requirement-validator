from rich.console import Console
from rich.panel import Panel
from validator.schema import ResultadoAnalise

console = Console()

def imprimir_resultado(resultado: ResultadoAnalise) -> None:
    selo = "[bold green]COMPLETO[/]" if resultado.completo else "[bold red]INCOMPLETO[/]"
    console.print(f"\n{selo}\n")

    for c in resultado.criterios:
        marca = "[green]✓[/]" if c.atende else "[red]✕[/]"
        console.print(f"{marca} [bold]{c.nome}[/] — {c.justificativa}")

    if resultado.perguntas_abertas:
        console.print("\n[yellow bold]Perguntas em aberto:[/]")
        for p in resultado.perguntas_abertas:
            console.print(f"  • {p}")

    if resultado.sugestao_reescrita:
        console.print(Panel(
            resultado.sugestao_reescrita.user_story
            + "\n\n" + "\n\n".join(resultado.sugestao_reescrita.criterios_aceite_gherkin),
            title="Sugestão de reescrita",
            border_style="blue",
        ))