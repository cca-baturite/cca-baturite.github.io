"""Gerador dos guias específicos do SEI (uma página por procedimento, valendo para celular e computador).

Uso (na raiz do repositório, com Python 3.11 ou mais novo, sem instalar nada):
    python3 ferramentas/guias-especificos/gerar.py            # gera todos os procedimentos
    python3 ferramentas/guias-especificos/gerar.py reajuste-matricula
    python3 ferramentas/guias-especificos/gerar.py --conferir # só confere se as páginas estão atualizadas

Como funciona
- modelo/passos.html: os passos comuns (entrar, processo novo, tipo, especificação, nível de acesso,
  requerimento, salvar, anexar, peticionar), escritos UMA vez, com as telas e o texto dos dois aparelhos.
- modelo/problemas.html: os cartões comuns de "Algo deu errado?".
- modelo/pagina.html: o casco da página (cabeçalho, topo, passo a passo, índice, rodapé).
- procedimentos/<nome>.toml: o que é do procedimento (nome, especificação, Solicito, modelo de texto,
  anexos, datas, botões, fases, âncoras antigas).
- procedimentos/<nome>.html: as partes próprias em HTML (contexto, passos próprios, critérios,
  perguntas frequentes, contatos).
A página gerada vai para guias/<arquivo>. Não edite a página gerada: edite o modelo ou o procedimento e gere de novo.

Sintaxe dos modelos
- {{chave}}             valor do .toml (texto ou HTML) ou valor calculado (lista abaixo).
- {{passo:chave}}       número do passo (ex.: {{passo:requerimento}} → 7).
- {{#se cond}}…{{/se}}  e {{#se nao cond}}…{{/se}}  (podem ficar uns dentro dos outros).
  Condições: anexos, um_anexo, varios_anexos, outro, e qualquer chave verdadeira do .toml.
- <!-- passo: chave | Título | fase -->  começa um passo (fases: preparar, abrir, concluir, acompanhar).
- <!-- parte: nome -->                  começa uma parte do .html do procedimento.
- <!-- problema: condição -->           (modelo/problemas.html) começa um cartão; "sempre" ou uma condição.
Valores calculados: modelo_requerimento_html, campos_anexos, lista_anexos, anexo_unico, total_passos.
"""
import html
import re
import sys
import tomllib
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent.parent
GUIAS = RAIZ / 'guias'
SEI_URL = ('https://sei.ifce.edu.br/sei/controlador_externo.php?acao=usuario_externo_logar&amp;'
           'acao_origem=usuario_externo_enviar_cadastro&amp;id_orgao_acesso_externo=0')
FASES = ['preparar', 'abrir', 'concluir', 'acompanhar']
FASES_PADRAO = {
    'preparar': ('Prepare e acesse', 'Organize o que precisa e entre no SEI.'),
    'abrir': ('Abra e preencha', 'Crie o processo e preencha o documento principal.'),
    'concluir': ('Anexe e conclua', 'Anexe os documentos, peticione e assine.'),
    'acompanhar': ('Acompanhe o resultado', 'Consulte a tramitação e confirme o resultado.'),
}
MARCA = re.compile(r'<!--\s*(passo|parte|problema):\s*(.*?)\s*-->')


class Erro(Exception):
    pass


# ---------------------------------------------------------------- modelos
def blocos(texto):
    """Divide um arquivo nos marcadores <!-- passo|parte|problema: … -->. Devolve [(tipo, argumento, corpo)]."""
    marcas = list(MARCA.finditer(texto))
    saida = []
    for i, m in enumerate(marcas):
        fim = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        saida.append((m.group(1), m.group(2), texto[m.end():fim].strip()))
    return saida


def condicao(nome, ctx):
    neg = nome.startswith('nao ')
    chave = nome[4:].strip() if neg else nome.strip()
    if chave not in ctx:
        raise Erro(f'condição desconhecida: {nome!r}')
    valor = bool(ctx[chave])
    return not valor if neg else valor


def condicionais(texto, ctx):
    """Resolve {{#se …}}…{{/se}} (com aninhamento)."""
    tok = re.compile(r'\{\{#se ([^}]+)\}\}|\{\{/se\}\}')
    saida, pilha, pos = [], [], 0
    ativo = lambda: all(pilha)
    for m in tok.finditer(texto):
        if ativo():
            saida.append(texto[pos:m.start()])
        if m.group(1):
            pilha.append(ativo() and condicao(m.group(1), ctx))
        else:
            if not pilha:
                raise Erro('{{/se}} sem {{#se}}')
            pilha.pop()
        pos = m.end()
    if pilha:
        raise Erro('{{#se}} sem {{/se}}')
    saida.append(texto[pos:])
    return ''.join(saida)


def preenche(texto, ctx, numeros=None):
    texto = condicionais(texto, ctx)

    def troca(m):
        chave = m.group(1).strip()
        if chave.startswith('passo:'):
            k = chave[6:]
            if numeros is None or k not in numeros:
                raise Erro(f'passo inexistente nesta página: {k!r} (use {{{{#se …}}}} se ele for opcional)')
            return str(numeros[k])
        if chave not in ctx:
            raise Erro(f'lacuna sem valor: {{{{{chave}}}}}')
        v = ctx[chave]
        return v if isinstance(v, str) else str(v)
    for _ in range(4):  # valores podem conter outras lacunas
        novo = re.sub(r'\{\{([^#/}][^}]*)\}\}', troca, texto)
        if novo == texto:
            break
        texto = novo
    return texto


# ---------------------------------------------------------------- partes calculadas
def esc(t):
    return html.escape(t, quote=True)


def link(texto, url, classe='', externo=None):
    externo = url.startswith('http') if externo is None else externo
    cls = f' class="{classe}"' if classe else ''
    if externo:
        return (f'<a aria-label="{esc(re.sub("<[^>]+>", "", texto))} – abre em nova guia"{cls} href="{url}" '
                f'rel="noopener noreferrer" target="_blank" title="Abre em nova guia">{texto}</a>')
    return f'<a{cls} href="{url}">{texto}</a>'


def campos(pares):
    return ('<div class="field-grid">' +
            ''.join(f'<div class="field-card"><strong>{a}</strong>{b}</div>' for a, b in pares) + '</div>')


def caixa_copia(texto, rotulo='Copiar modelo'):
    return (f'<div class="copy-box"><pre>{esc(texto)}</pre><div class="copy-actions">'
            f'<button class="copy-button" data-copy="{esc(texto)}" type="button">{rotulo}</button></div></div>')


def calculados(p):
    anexos = p.get('anexos', [])
    ctx = {k: v for k, v in p.items() if isinstance(v, (str, int, float, bool))}
    ctx.update(anexos=bool(anexos), um_anexo=len(anexos) == 1, varios_anexos=len(anexos) > 1,
               outro=p.get('solicito', 'Outro') == 'Outro', sei_url=SEI_URL)
    ctx.setdefault('tipo_processo', 'Aluno: Requerimento Geral')
    ctx.setdefault('solicito', 'Outro')
    ctx.setdefault('solicito_texto', p.get('especificacao', ''))
    ctx.setdefault('aviso_requerimento', '')
    modelo = preenche(p.get('modelo_requerimento', '').strip('\n'), ctx)
    ctx['modelo_requerimento_html'] = caixa_copia(modelo) if modelo else ''
    ctx['lista_anexos'] = ('<ul class="checklist">' + ''.join(f'<li>{a["descricao"]}</li>' for a in anexos) + '</ul>') if anexos else ''
    ctx['anexo_unico'] = anexos[0]['complemento'] if len(anexos) == 1 else ''
    blocos_anexo = []
    for a in anexos:
        bloco = campos([('Complemento do Tipo de Documento', a['complemento'])])
        if a.get('formato'):
            bloco += f'<p class="pv2-formato-anexo"><strong>Formato:</strong> {a["formato"]}</p>'
        blocos_anexo.append(bloco)
    ctx['campos_anexos'] = ''.join(blocos_anexo)
    return ctx


# ---------------------------------------------------------------- página
def gera(nome):
    dados_toml = PASTA / 'procedimentos' / f'{nome}.toml'
    p = tomllib.loads(dados_toml.read_text(encoding='utf-8'))
    ctx = calculados(p)
    proprio = {'passo': {}, 'parte': {}, 'problema': []}
    arq_html = PASTA / 'procedimentos' / f'{nome}.html'
    if arq_html.exists():
        for tipo, arg, corpo in blocos(arq_html.read_text(encoding='utf-8')):
            if tipo == 'passo':
                chave, titulo, fase = [x.strip() for x in arg.split('|')]
                proprio['passo'][chave] = (titulo, fase, corpo)
            elif tipo == 'parte':
                proprio['parte'][arg] = corpo
            else:
                proprio['problema'].append((arg, corpo))

    # ----- passos: próprios antes + comuns (anexar só com anexos) + próprios depois
    comuns = []
    for tipo, arg, corpo in blocos((PASTA / 'modelo' / 'passos.html').read_text(encoding='utf-8')):
        chave, titulo, fase = [x.strip() for x in arg.split('|')]
        if chave == 'anexar' and not ctx['anexos']:
            continue
        comuns.append((chave, titulo, fase, corpo))
    def proprios(lista):
        try:
            return [(k, *proprio['passo'][k]) for k in lista]
        except KeyError as e:
            raise Erro(f'passo próprio {e} citado no .toml, mas não está no .html')
    passos = proprios(p.get('passos_antes', [])) + comuns + proprios(p.get('passos_depois', []))
    titulos = p.get('titulos', {})
    passos = [(k, titulos.get(k, t), f, c) for k, t, f, c in passos]
    numeros = {k: i + 1 for i, (k, *_r) in enumerate(passos)}
    ctx['total_passos'] = len(passos)
    for _k, _t, f, _c in passos:
        if f not in FASES:
            raise Erro(f'fase desconhecida: {f!r}')
    fases_usadas = [f for f in FASES if any(x[2] == f for x in passos)]
    nome_fase = {}
    for f in fases_usadas:
        padrao = FASES_PADRAO[f]
        if f == 'concluir' and not ctx['anexos']:
            padrao = ('Peticione e conclua', 'Confira o pedido, peticione e assine.')
        conf = p.get('fases', {}).get(f, {})
        nome_fase[f] = (preenche(conf.get('nome', padrao[0]), ctx), preenche(conf.get('resumo', padrao[1]), ctx))
    ancoras = p.get('ancoras', {})

    html_passos, vista = [], set()
    for i, (chave, titulo, fase, corpo) in enumerate(passos, start=1):
        k = fases_usadas.index(fase) + 1
        inicio = fase not in vista
        vista.add(fase)
        ids = [chave] + [a for a in ancoras.get(chave, []) if a != chave]
        anc = ''.join(f'<span class="pv2-ancora" id="{a}"></span>' for a in ids)
        atributos = f' class="pv2-fase is-inicio" id="fase-{k}"' if inicio else ' class="pv2-fase"'
        fase_html = f'<p{atributos}><span>Fase {k} de {len(fases_usadas)}</span> {nome_fase[fase][0]}</p>'
        titulo_html = preenche(titulo, ctx, numeros)
        html_passos.append(
            f'<section aria-labelledby="t-passo-{i}" class="article-section pv2-passo" data-passo="{i}" id="passo-{i}">'
            f'{anc}{fase_html}<h3 id="t-passo-{i}"><span class="step-number">{i}</span><span>{titulo_html}</span></h3>\n'
            f'{preenche(corpo, ctx, numeros)}\n</section>')
        passos[i - 1] = (chave, titulo_html, fase, None)

    # ----- fases (percurso)
    fases_html = ''.join(
        f'<li><a class="general-phase-card" href="#fase-{i}"><span class="general-phase-number">{i}</span>'
        f'<div><strong>{nome_fase[f][0]}</strong><span>{nome_fase[f][1]}</span></div></a></li>'
        for i, f in enumerate(fases_usadas, start=1))

    # ----- conferência final
    conf = [f'A Especificação é <strong>{ctx["especificacao"]}</strong> e a cidade é <strong>Baturité</strong>.',
            'O nível de acesso do documento principal é <strong>Restrito</strong>, com a hipótese legal <strong>Informação Pessoal</strong>.',
            ('O Requerimento Geral Discente foi preenchido, com <strong>Outro: ' + ctx['solicito_texto'] + '</strong>, e salvo.')
            if ctx['outro'] else f'O Requerimento Geral Discente foi preenchido, com <strong>{ctx["solicito"]}</strong>, e salvo.']
    for a in p.get('anexos', []):
        conf.append(f'<strong>{a["complemento"]}</strong> aparece na tabela de documentos, com Restrito e Informação Pessoal.')
    conf += [preenche(x, ctx) for x in p.get('conferencia_extra', [])]
    conf.append('A função Aluna ou Aluno foi selecionada e o peticionamento foi assinado.')
    conferencia = ('<section class="article-section pv2-conclusao" id="conferencia"><h2>Conferência final</h2><ul class="check-list">' +
                   ''.join(f'<li>{x}</li>' for x in conf) + '</ul></section>')

    # ----- problemas: comuns (conforme as condições) + próprios
    cartoes = []
    for _t, arg, corpo in blocos((PASTA / 'modelo' / 'problemas.html').read_text(encoding='utf-8')):
        if arg == 'sempre' or condicao(arg, ctx):
            cartoes.append(preenche(corpo, ctx, numeros))
    cartoes += [preenche(corpo, ctx, numeros) for arg, corpo in proprio['problema'] if arg == 'sempre' or condicao(arg, ctx)]

    partes = {k: preenche(v, ctx, numeros) for k, v in proprio['parte'].items()}

    # ----- topo
    botoes = ''.join(link(preenche(b['texto'], ctx), b.get('url', SEI_URL),
                          'button button-primary' if b.get('principal') else 'button button-secondary')
                     for b in p.get('botoes', []))
    per = p.get('periodo')
    periodo = ''
    if per:
        periodo = (f'<div class="pv2-periodo" id="periodo"><p class="pv2-periodo-titulo">{preenche(per["titulo"], ctx)}</p>'
                   f'<p class="pv2-periodo-datas">{per["datas"]}</p><p>{preenche(per.get("texto", ""), ctx)}</p></div>')
    resumo = ''
    if p.get('resumo'):
        resumo = '<div class="quick-grid">' + ''.join(
            f'<div class="quick-item"><strong>{r["titulo"]}</strong><span>{r["texto"]}</span></div>' for r in p['resumo']) + '</div>'

    # ----- índice
    def secoes(trecho):
        return re.findall(r'<section[^>]*\bid="([^"]+)"[^>]*>\s*(?:<p class="eyebrow">[^<]*</p>)?\s*<h2[^>]*>(.*?)</h2>', trecho, re.S)
    def li(href, texto, extra=''):
        return f'<li{extra}><a href="#{href}">{re.sub(r"<[^>]+>", "", texto)}</a></li>'
    comece = ([li('periodo', preenche(per['titulo'], ctx))] if per else [])
    comece += [li(i, t) for i, t in secoes(partes.get('contexto', ''))]
    comece += [li(f'fase-{i}', f'Fase {i}: {nome_fase[f][0]}') for i, f in enumerate(fases_usadas, start=1)]
    lista_passos = [li(f'passo-{i}', f'Passo {i}: {t}') for i, (_k, t, _f, _c) in enumerate(passos, start=1)]
    depois = [li('conferencia', 'Conferência final')]
    depois += [li(i, t) for i, t in secoes(partes.get('depois', ''))]
    for c in cartoes:
        m = re.search(r'<details([^>]*)\bid="([^"]+)"[^>]*><summary>.*?<strong>(.*?)</strong>', c, re.S)
        ap = re.search(r'data-aparelho="(\w+)"', m.group(1)) if m else None
        if m:
            depois.append(li(m.group(2), m.group(3), f' data-aparelho="{ap.group(1)}"' if ap else ''))
    depois += [li(i, t) for i, t in secoes(partes.get('faq', ''))]
    depois += [li(i, t) for i, t in secoes(partes.get('contatos', ''))]
    grupos = [('Comece aqui', comece), ('Passo a passo', lista_passos), ('Depois dos passos', depois)]
    indice = ''.join(f'<div class="pv2-indice-grupo"><h3>{g}</h3><ul>{"".join(itens)}</ul></div>' for g, itens in grupos if itens)

    pagina_ctx = dict(ctx)
    pagina_ctx.update(
        periodo_html=periodo, botoes_html=botoes, resumo_html=resumo, fases_html=fases_html,
        contexto=partes.get('contexto', ''), passos_html='\n'.join(html_passos), conferencia_html=conferencia,
        depois=partes.get('depois', ''), problemas_html='\n'.join(cartoes), faq=partes.get('faq', ''),
        contatos=partes.get('contatos', ''), indice_html=indice, total_fases=len(fases_usadas),
        aviso_gerado='Página gerada por ferramentas/guias-especificos/gerar.py a partir de procedimentos/' + nome +
                     '.toml e .html e do modelo comum. Não edite aqui: edite a fonte e gere de novo.')
    for chave in ('titulo', 'titulo_pagina', 'descricao', 'eyebrow', 'lead', 'atualizacao', 'arquivo', 'nome'):
        if chave not in pagina_ctx:
            raise Erro(f'falta {chave!r} em {dados_toml.name}')
    modelo = (PASTA / 'modelo' / 'pagina.html').read_text(encoding='utf-8')
    saida = preenche(modelo, pagina_ctx, numeros)
    sobra = re.findall(r'\{\{[^}]*\}\}', saida)
    if sobra:
        raise Erro(f'lacunas não resolvidas: {sobra[:5]}')
    ids = re.findall(r'\sid="([^"]+)"', saida)
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    if repetidos:
        raise Erro(f'ids repetidos na página: {repetidos}')
    return p['arquivo'], saida


def main(args):
    conferir = '--conferir' in args
    nomes = [a for a in args if not a.startswith('--')] or sorted(f.stem for f in (PASTA / 'procedimentos').glob('*.toml'))
    desatualizadas = []
    for nome in nomes:
        try:
            arquivo, saida = gera(nome)
        except Erro as e:
            sys.exit(f'{nome}: {e}')
        destino = GUIAS / arquivo
        atual = destino.read_text(encoding='utf-8') if destino.exists() else ''
        if conferir:
            if atual != saida:
                desatualizadas.append(arquivo)
            continue
        if atual != saida:
            destino.write_text(saida, encoding='utf-8')
            print(f'{arquivo}: gerada.')
        else:
            print(f'{arquivo}: sem mudança.')
    if conferir:
        if desatualizadas:
            sys.exit('Páginas desatualizadas (rode o gerador): ' + ', '.join(desatualizadas))
        print('Todas as páginas geradas estão atualizadas.')


if __name__ == '__main__':
    main(sys.argv[1:])
