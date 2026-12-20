#!/usr/bin/env python3
"""Mapa das capturas de tela dos Guias da CCA: onde cada imagem aparece.

Uso (na raiz do repositório):
  python3 ferramentas/mapa_imagens.py                 # todas as imagens de guias/assets/sei/media
  python3 ferramentas/mapa_imagens.py --pagina reajuste   # só as páginas cujo nome contém "reajuste"
  python3 ferramentas/mapa_imagens.py --csv mapa.csv  # também grava uma planilha (abre no Excel ou no Google Planilhas)

Para que serve: quando o SEI muda de visual, a mesma captura pode estar em várias páginas (o guia detalhado,
o resumo visual, o guia do Reajuste...). O mapa mostra, para cada arquivo, todas as páginas e o trecho
(passo ou seção) em que ele aparece, para trocar a imagem em todos os lugares de uma vez.
Ao trocar uma imagem: mantenha o mesmo nome de arquivo (todas as páginas mudam juntas) ou troque o nome em
todas as páginas listadas; atualize width/height no <img> e revise o texto alternativo (alt) e a legenda.
No fim, lista os arquivos da pasta que nenhuma página usa.
Só usa Python 3, sem instalar nada.
"""
import argparse
import csv
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GUIAS = RAIZ / 'guias'
PASTA = 'assets/sei/media/'
TITULOS = ('h1', 'h2', 'h3', 'h4', 'summary')


class Leitor(HTMLParser):
    """Guarda cada <img> da pasta de capturas com o trecho em que aparece (id e título mais próximos)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pilha = []          # (tag, id) dos elementos abertos
        self.titulo = ''         # último título lido
        self.lendo = None
        self.buffer = []
        self.achados = []        # (arquivo, largura, altura, alt, id do trecho, título)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ('img', 'br', 'meta', 'link', 'input', 'source', 'hr'):
            self.pilha.append((tag, a.get('id') or ''))
        if tag in TITULOS:
            self.lendo, self.buffer = tag, []
        if tag == 'img' and (a.get('src') or '').startswith(PASTA):
            trecho = next((i for _, i in reversed(self.pilha) if i), '')
            self.achados.append((a['src'][len(PASTA):], a.get('width', ''), a.get('height', ''),
                                 ' '.join((a.get('alt') or '').split()), trecho, self.titulo))

    def handle_endtag(self, tag):
        if tag == self.lendo:
            texto = ' '.join(' '.join(self.buffer).split())  # "10" + "Peticionar e assinar" -> "10 Peticionar e assinar"
            if texto:
                self.titulo = texto
            self.lendo = None
        for k in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[k][0] == tag:
                del self.pilha[k:]
                break

    def handle_data(self, data):
        if self.lendo:
            self.buffer.append(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--pagina', help='só as páginas cujo nome contém este texto')
    ap.add_argument('--csv', help='grava também uma planilha CSV neste arquivo')
    args = ap.parse_args()

    usos = defaultdict(list)
    for pagina in sorted(GUIAS.glob('*.html')):
        if args.pagina and args.pagina not in pagina.name:
            continue
        leitor = Leitor()
        leitor.feed(pagina.read_text(encoding='utf-8'))
        for arquivo, w, h, alt, trecho, titulo in leitor.achados:
            usos[arquivo].append((pagina.name, trecho, titulo, w, h, alt))

    if not usos:
        print('Nenhuma imagem encontrada.')
        return 0
    paginas = {u[0] for lista in usos.values() for u in lista}
    varias = sum(1 for lista in usos.values() if len({u[0] for u in lista}) > 1)
    print('%d imagens diferentes em %d páginas; %d aparecem em mais de uma página.\n' % (len(usos), len(paginas), varias))
    for arquivo in sorted(usos, key=lambda a: (-len({u[0] for u in usos[a]}), usos[a][0][0], a)):
        lista = usos[arquivo]
        w, h = lista[0][3], lista[0][4]
        print('%s  (%s × %s)' % (arquivo, w or '?', h or '?'))
        print('   %s' % (lista[0][5] or '(sem texto alternativo)'))
        for pagina, trecho, titulo, *_ in lista:
            print('   - %s%s  %s' % (pagina, '#' + trecho if trecho else '', titulo))
        print()

    if not args.pagina:
        pasta = GUIAS / PASTA
        sobra = sorted(p.name for p in pasta.iterdir() if p.is_file() and p.name not in usos) if pasta.is_dir() else []
        ocultos = [n for n in sobra if n.startswith('.')]
        sobra = [n for n in sobra if not n.startswith('.')]
        if sobra:
            print('Imagens da pasta que nenhuma página usa (%d):' % len(sobra))
            for nome in sobra:
                print('   ' + nome)
        if ocultos:
            print('Arquivos ocultos na pasta, provavelmente restos de envio (%d):' % len(ocultos))
            for nome in ocultos:
                print('   ' + nome)

    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f, delimiter=';')
            w.writerow(['arquivo', 'largura', 'altura', 'página', 'trecho', 'título do trecho', 'texto alternativo'])
            for arquivo in sorted(usos):
                for pagina, trecho, titulo, lw, lh, alt in usos[arquivo]:
                    w.writerow([arquivo, lw, lh, pagina, trecho, titulo, alt])
        print('\nPlanilha gravada em %s' % args.csv)
    return 0


if __name__ == '__main__':
    sys.exit(main())
