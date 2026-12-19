#!/usr/bin/env python3
"""Confere os links internos dos Guias da CCA antes de publicar.

Uso (na raiz do repositório):  python3 ferramentas/conferir_links.py

O que confere, sem instalar nada (só Python 3):
  - em cada página .html (raiz e guias/): links para outras páginas, arquivos e imagens do site
    e os trechos depois do "#" (por exemplo, sei.html#situacao-aguardando precisa ter id="situacao-aguardando");
  - em guias/assets/busca.json: o endereço de cada item da busca.
Links para fora do site (https://, mailto:, tel:) não são conferidos.

Termina com "Nenhum link quebrado." ou com a lista dos problemas (e código de saída 1).
Por que existe: a área do SEI chega ao mesmo item por vários caminhos (perguntas, situações, mensagens,
índice e busca). Se um item mudar de nome, este script mostra qual link ficou apontando para o lugar errado.
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

RAIZ = Path(__file__).resolve().parent.parent
FORA = ('http:', 'https:', 'mailto:', 'tel:', 'javascript:', 'data:', '//')


class Leitor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.links = set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.add(a['id'])
        if tag == 'a' and a.get('name'):
            self.ids.add(a['name'])
        for chave in ('href', 'src'):
            valor = a.get(chave)
            if valor is not None and not (tag == 'link' and a.get('rel') in ('preconnect', 'dns-prefetch')):
                self.links.append((self.getpos()[0], valor.strip()))


_cache = {}


def ler(pagina):
    if pagina not in _cache:
        leitor = Leitor()
        leitor.feed(pagina.read_text(encoding='utf-8'))
        _cache[pagina] = leitor
    return _cache[pagina]


def confere(origem, endereco, base):
    """Devolve o problema do link, ou None se estiver certo."""
    if not endereco or endereco.startswith(FORA):
        return None
    partes = urlsplit(endereco)
    caminho, trecho = unquote(partes.path), unquote(partes.fragment)
    if not caminho:
        alvo = origem
    elif caminho.startswith('/'):          # a partir da raiz do site (ex.: /guias/sei.html, na página 404)
        alvo = (RAIZ / caminho.lstrip('/')).resolve()
    else:
        alvo = (base / caminho).resolve()
    if caminho and caminho.endswith('/'):
        alvo = alvo / 'index.html'
    if not alvo.exists():
        return 'arquivo não existe'
    if trecho and trecho != 'top' and alvo.suffix == '.html' and trecho not in ler(alvo).ids:
        return 'não há id="%s" em %s' % (trecho, alvo.relative_to(RAIZ))
    return None


def main():
    problemas = []
    paginas = sorted(list(RAIZ.glob('*.html')) + list((RAIZ / 'guias').glob('*.html')))
    for pagina in paginas:
        for linha, endereco in ler(pagina).links:
            erro = confere(pagina, endereco, pagina.parent)
            if erro:
                problemas.append('%s:%d  %s  →  %s' % (pagina.relative_to(RAIZ), linha, endereco, erro))
    busca = RAIZ / 'guias' / 'assets' / 'busca.json'
    if busca.exists():
        for item in json.loads(busca.read_text(encoding='utf-8')):
            erro = confere(busca, item.get('u', ''), RAIZ / 'guias')
            if erro:
                problemas.append('guias/assets/busca.json  "%s"  %s  →  %s' % (item.get('t', ''), item.get('u'), erro))
    print('%d páginas e a busca conferidas.' % len(paginas))
    if problemas:
        print('%d link(s) quebrado(s):' % len(problemas))
        print('\n'.join('  ' + p for p in problemas))
        return 1
    print('Nenhum link quebrado.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
