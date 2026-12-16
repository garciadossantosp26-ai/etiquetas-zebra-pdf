# Etiquetas Zebra PDF

Ferramenta em Python que converte PDFs de etiquetas de envio em folha A4 (4 etiquetas por página) em um PDF com **uma etiqueta por página no tamanho 100 x 150 mm**, pronto para impressoras térmicas Zebra.

## O problema

Marketplaces costumam gerar as etiquetas de envio em folhas A4, com 4 etiquetas por página. Para imprimir em impressora térmica (rolo de 100 x 150 mm), a equipe da expedição precisava recortar e ajustar cada arquivo manualmente. Isso tomava tempo e gerava etiquetas cortadas, fora de escala ou desalinhadas.

## A solução

O script lê o PDF original, divide cada página A4 em 4 quadrantes e gera uma nova página no tamanho exato do rolo térmico para cada etiqueta. Quadrantes vazios, comuns na última folha, são descartados automaticamente.

```
 Folha A4 (entrada)              PDF de saída (100 x 150 mm)
┌───────────┬───────────┐        ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐
│ Etiqueta 1│ Etiqueta 2│   ->   │   1   │ │   2   │ │   3   │ │   4   │
├───────────┼───────────┤        │       │ │       │ │       │ │       │
│ Etiqueta 3│ Etiqueta 4│        └───────┘ └───────┘ └───────┘ └───────┘
└───────────┴───────────┘
```

## Resultados

- Fim dos ajustes manuais de impressão na expedição.
- Etiquetas padronizadas, sempre no tamanho certo do rolo.
- Um arquivo com dezenas de etiquetas é convertido de uma só vez, sem edição manual.

## Tecnologias

- Python 3.10+
- [PyMuPDF](https://pymupdf.readthedocs.io/) (manipulação de PDF)
- argparse e pathlib (biblioteca padrão)

## Como usar

1. Instale a dependência:

   ```bash
   pip install -r requirements.txt
   ```

2. Rode o script:

   ```bash
   # pega o PDF mais recente da pasta do script
   python etiquetas_zebra.py

   # ou informe o arquivo de entrada e, se quiser, o de saída
   python etiquetas_zebra.py etiquetas.pdf -o prontas.pdf
   ```

3. Imprima o arquivo `etiquetas_zebra_prontas.pdf` na impressora Zebra com papel 100 x 150 mm, em escala 100% ("tamanho real").

### Opções

| Opção | O que faz |
|---|---|
| `entrada` | PDF de entrada. Se omitido, usa o PDF mais recente da pasta. |
| `-o`, `--saida` | Nome do PDF gerado. Padrão: `etiquetas_zebra_prontas.pdf`. |
| `--manter-brancos` | Não descarta quadrantes em branco. |

## Como funciona

1. Abre o PDF de entrada com PyMuPDF.
2. Para cada página, calcula os 4 quadrantes a partir do tamanho da página.
3. Renderiza cada quadrante em baixa resolução e mede quantos pixels não são brancos, para detectar etiquetas vazias.
4. Cria uma página de 100 x 150 mm e insere o quadrante como conteúdo vetorial (`show_pdf_page`), então o código de barras continua nítido.
5. Salva o PDF final compactado.

## Autor

**Paulo Antonio Garcia dos Santos**
Automação de processos com Python | Análise de Dados | Logística

- [Portfólio](https://garciadossantosp26-ai.github.io/paulo-antonio.github.io/)
- [LinkedIn](https://www.linkedin.com/in/paulo-antonio-garcia-dos-santos-504220277/)
