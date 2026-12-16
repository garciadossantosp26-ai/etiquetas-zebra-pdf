"""
Etiquetas Zebra PDF
===================

Converte PDFs de etiquetas de envio que vêm em folha A4 (4 etiquetas por página,
como os gerados por marketplaces) em um PDF com UMA etiqueta por página, no
tamanho do rolo térmico 100 x 150 mm, pronto para imprimir em impressoras Zebra.

- Divide cada página A4 em 4 quadrantes (as linhas de corte do PDF original).
- Gera uma página 100 x 150 mm para cada quadrante.
- Ignora quadrantes em branco (comum na última folha, quando o total de
  etiquetas não é múltiplo de 4).

Uso:
    python etiquetas_zebra.py                       # pega o PDF mais recente da pasta
    python etiquetas_zebra.py entrada.pdf           # arquivo específico
    python etiquetas_zebra.py entrada.pdf -o saida.pdf
    python etiquetas_zebra.py entrada.pdf --manter-brancos

Autor: Paulo Antonio Garcia dos Santos
"""

import argparse
import sys
from pathlib import Path

import fitz  # PyMuPDF

# Rolo térmico padrão 100 x 150 mm, em pontos (1 mm = 72 / 25,4 pt)
MM_PARA_PT = 72 / 25.4
LARGURA_ETIQUETA = 100 * MM_PARA_PT   # ~283,46 pt
ALTURA_ETIQUETA = 150 * MM_PARA_PT    # ~425,20 pt

NOME_SAIDA_PADRAO = "etiquetas_zebra_prontas.pdf"

# Um quadrante é considerado em branco se menos de 0,5% dos pixels não forem brancos
LIMITE_PIXEL_BRANCO = 240
LIMITE_CONTEUDO = 0.005


def quadrantes(pagina: fitz.Page) -> list[fitz.Rect]:
    """Divide a página em 4 quadrantes, na ordem de leitura."""
    r = pagina.rect
    meio_x, meio_y = r.width / 2, r.height / 2
    return [
        fitz.Rect(0, 0, meio_x, meio_y),                 # superior esquerdo
        fitz.Rect(meio_x, 0, r.width, meio_y),           # superior direito
        fitz.Rect(0, meio_y, meio_x, r.height),          # inferior esquerdo
        fitz.Rect(meio_x, meio_y, r.width, r.height),    # inferior direito
    ]


def quadrante_em_branco(pagina: fitz.Page, area: fitz.Rect) -> bool:
    """Renderiza o quadrante em baixa resolução e verifica se ele está vazio."""
    pix = pagina.get_pixmap(matrix=fitz.Matrix(0.3, 0.3), clip=area, colorspace=fitz.csGRAY)
    pixels = pix.samples
    if not pixels:
        return True
    escuros = sum(1 for p in pixels if p < LIMITE_PIXEL_BRANCO)
    return escuros / len(pixels) < LIMITE_CONTEUDO


def converter(entrada: Path, saida: Path, manter_brancos: bool = False) -> int:
    """Gera o PDF de etiquetas individuais. Devolve quantas etiquetas foram criadas."""
    origem = fitz.open(entrada)
    destino = fitz.open()
    ignorados = 0

    try:
        for num_pagina, pagina in enumerate(origem):
            for area in quadrantes(pagina):
                if not manter_brancos and quadrante_em_branco(pagina, area):
                    ignorados += 1
                    continue
                nova = destino.new_page(width=LARGURA_ETIQUETA, height=ALTURA_ETIQUETA)
                nova.show_pdf_page(nova.rect, origem, num_pagina, clip=area)

        total = len(destino)
        if total == 0:
            print("Nenhuma etiqueta encontrada no PDF.")
            return 0

        destino.save(saida, garbage=3, deflate=True)
        print(f"{total} etiqueta(s) gerada(s) em: {saida}")
        if ignorados:
            print(f"{ignorados} quadrante(s) em branco ignorado(s).")
        return total
    finally:
        destino.close()
        origem.close()


def pdf_mais_recente(pasta: Path) -> Path | None:
    candidatos = [p for p in pasta.glob("*.pdf") if p.name != NOME_SAIDA_PADRAO]
    return max(candidatos, key=lambda p: p.stat().st_mtime) if candidatos else None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Converte etiquetas A4 (4 por folha) em etiquetas 100x150 mm para impressoras Zebra."
    )
    parser.add_argument("entrada", nargs="?", help="PDF de entrada (padrão: o PDF mais recente da pasta)")
    parser.add_argument("-o", "--saida", help=f"PDF de saída (padrão: {NOME_SAIDA_PADRAO})")
    parser.add_argument("--manter-brancos", action="store_true",
                        help="não ignora quadrantes em branco")
    args = parser.parse_args()

    pasta = Path(__file__).resolve().parent
    entrada = Path(args.entrada) if args.entrada else pdf_mais_recente(pasta)
    if not entrada or not entrada.exists():
        sys.exit("Nenhum PDF encontrado. Informe o arquivo: python etiquetas_zebra.py entrada.pdf")

    saida = Path(args.saida) if args.saida else entrada.with_name(NOME_SAIDA_PADRAO)
    print(f"Processando: {entrada.name}")
    converter(entrada, saida, args.manter_brancos)


if __name__ == "__main__":
    main()
