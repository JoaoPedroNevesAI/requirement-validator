import argparse
import sys
from validator.client import chamar_modelo
from validator.parser import parsear_resposta, RespostaInvalidaError
from validator.formatter import imprimir_resultado, console

def main():
    parser = argparse.ArgumentParser(description="Validador de requisitos com IA")
    parser.add_argument("requisito", nargs="?", help="Texto do requisito a analisar")
    parser.add_argument("--arquivo", "-f", help="Caminho de um .txt com o requisito")
    args = parser.parse_args()

    if args.arquivo:
        texto = open(args.arquivo, encoding="utf-8").read().strip()
    elif args.requisito:
        texto = args.requisito
    else:
        texto = console.input("[bold]Cole o requisito:[/] ").strip()

    if not texto:
        console.print("[red]Nenhum requisito fornecido.[/]")
        sys.exit(1)

    with console.status("Analisando requisito..."):
        resposta_bruta = chamar_modelo(texto)

    try:
        resultado = parsear_resposta(resposta_bruta)
    except RespostaInvalidaError as e:
        console.print(f"[red]{e}[/]")
        sys.exit(1)

    imprimir_resultado(resultado)

if __name__ == "__main__":
    main()