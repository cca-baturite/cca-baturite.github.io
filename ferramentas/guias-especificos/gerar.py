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
Partes do .html do procedimento: destaque (logo depois do topo, ex.: "É esta a sua etapa?"), contexto (antes
dos passos, ex.: "Antes de começar"), passos próprios, depois, sobre (complemento do passo a passo: quando
usar, regras do ROD, exceções, análise; subtítulos em <h3>), faq (também dentro de "Sobre"), contatos.
Tramitação ("Depois de enviar"): [[tramitacao]] (quem, titulo, texto) e [tramitacao_resultado] (deferido,
indeferido) no .toml.
Simulador: com [simulador] no .toml, a página ganha "Praticar no simulador" e o gerador escreve o caso deste
procedimento em guias/simulador-sei.html (entre os marcadores "cenarios:inicio" e "cenarios:fim").
Telas com o valor escrito por cima: as capturas listadas em modelo/campos.json (gerado por medir_campos.py)
recebem, sobre o texto neutro, a especificação, o "Outro" do Solicito e o complemento do anexo.
"""
import html
import json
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
    ctx['simulador'] = bool(p.get('simulador'))
    ctx['simulador_url'] = f'simulador-sei.html?procedimento={p["_nome"]}' if p.get('simulador') else ''
    ctx.setdefault('sobre_titulo', 'Sobre este procedimento')
    ctx.setdefault('sobre_lead', 'Complemento do passo a passo: quando usar, regras e como o pedido é analisado.')
    modelo = preenche(p.get('modelo_requerimento', '').strip('\n'), ctx)
    ctx['modelo_requerimento_html'] = caixa_copia(modelo) if modelo else ''
    ctx['lista_anexos'] = ('<ul class="checklist">' + ''.join(f'<li>{a["descricao"]}</li>' for a in anexos) + '</ul>') if anexos else ''
    ctx['anexo_unico'] = anexos[0]['complemento'] if len(anexos) == 1 else ''
    ctx['campos_anexos'] = ''.join(
        f'<p class="pv2-formato-anexo"><strong>Formato {"do " + a["complemento"] if len(anexos) > 1 else "do arquivo"}:</strong> '
        f'{a["formato"]}</p>' for a in anexos if a.get('formato'))
    return ctx


# ---------------------------------------------------------------- telas com o valor escrito por cima
ICONES = {
    'pessoas': '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5"/><circle cx="17" cy="9" r="2.4"/><path d="M16 14.2c2.4.2 4 1.8 4.5 4.3"/>',
    'calendario': '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/>',
    'documento': '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M9.5 12h6M9.5 15.5h6"/>',
    'analise': '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.4 2.4 4.6-4.8"/>',
    'sim': '<circle cx="12" cy="12" r="8.5"/><path d="M8.3 12.3l2.5 2.5 4.9-5.1"/>',
    'nao': '<circle cx="12" cy="12" r="8.5"/><path d="M9 9l6 6M15 9l-6 6"/>',
}


def icone(nome):
    return ('<svg aria-hidden="true" class="pv2-icone" fill="none" stroke="currentColor" stroke-linecap="round" '
            f'stroke-linejoin="round" stroke-width="1.8" viewBox="0 0 24 24">{ICONES[nome]}</svg>')


def telas_vivas(trecho, ctx):
    """Nas capturas medidas em modelo/campos.json, escreve por cima do texto neutro ("Nome do procedimento",
    "Nome do documento") o valor deste procedimento. A imagem continua a mesma para todos os guias."""
    medidas = json.loads((PASTA / 'modelo' / 'campos.json').read_text(encoding='utf-8'))
    valores = {'especificacao': ctx.get('especificacao', ''),
               'solicito': ctx['solicito_texto'] if ctx['outro'] else '',
               'complemento': ctx['anexo_unico']}

    def troca(m):
        img = m.group(0)
        nome = re.search(r'src="assets/sei/media/([^"]+)"', img).group(1)
        med = medidas.get(nome)
        if not med:
            return img
        W, H = med['largura'], med['altura']
        spans = []
        for c in med['campos']:
            valor = valores.get(c['valor'], '')
            if not valor:
                continue
            fs, base = c['fs'], c['base']
            subida = 0.835 if c['fonte'] == 'serif' else 0.845  # da linha de base ao topo da caixa (line-height 1)
            if c['alinha'] == 'centro':
                esquerda, largura = (c['x'] + c['x1']) / 2, c['x1'] - c['x'] + 0.3 * fs
            else:
                esquerda, largura = c['x'] - 0.06 * fs, c['x1'] - c['x'] + 0.2 * fs
            classes = ['pv2-campo', f'pv2-campo-{c["fonte"]}', f'pv2-campo-{c["aparelho"]}']
            if c['alinha'] == 'centro':
                classes.append('pv2-campo-centro')
            estilo = (f'--x:{esquerda / W * 100:.3f}%;--y:{(base - subida * fs) / H * 100:.3f}%;'
                      f'--w:{largura / W * 100:.3f}%;--fs:{fs / W * 100:.4f}cqw;--cor:{c["cor"]};--fundo:{c["fundo"]}')
            spans.append(f'<span aria-hidden="true" class="{" ".join(classes)}" style="{estilo}">'
                         f'{esc(c["prefixo"] + valor)}</span>')
            if len(valor) > 45:
                print(f'aviso: "{valor}" é longo e pode passar da borda do campo em {nome}')
        if not spans:
            return img
        return f'<span class="pv2-tela-viva" style="--larg:{W}px">{img}{"".join(spans)}</span>'
    return re.sub(r'<img [^>]*src="assets/sei/media/[^"]+"[^>]*/>', troca, trecho)


def ficha_html(itens, ctx):
    if not itens:
        return ''
    partes = []
    for f in itens:
        ident = f' id="{f["id"]}"' if f.get('id') else ''
        nota = f'<span class="pv2-ficha-nota">{preenche(f["nota"], ctx)}</span>' if f.get('nota') else ''
        partes.append(f'<div class="pv2-ficha-item"{ident}><dt>{icone(f.get("icone", "documento"))}'
                      f'{preenche(f["titulo"], ctx)}</dt><dd>{preenche(f["texto"], ctx)}{nota}</dd></div>')
    return '<dl class="pv2-ficha">' + ''.join(partes) + '</dl>'


def tramitacao_html(p, ctx):
    """"Depois de enviar": as etapas por onde o processo passa e, no fim, os dois resultados."""
    etapas = p.get('tramitacao', [])
    if not etapas:
        return ''
    itens = [f'<li class="pv2-tram-etapa"><p class="pv2-tram-quem">{preenche(e["quem"], ctx)}</p>'
             f'<p class="pv2-tram-titulo">{preenche(e["titulo"], ctx)}</p><p>{preenche(e["texto"], ctx)}</p></li>'
             for e in etapas]
    res = p.get('tramitacao_resultado', {})
    if res:
        ramos = ''.join(
            f'<div class="pv2-tram-ramo is-{k}"><p class="pv2-tram-ramo-nome">{icone(ic)}{rot}</p>'
            f'<p>{preenche(res[k], ctx)}</p></div>'
            for k, rot, ic in (('deferido', 'Deferido', 'sim'), ('indeferido', 'Indeferido', 'nao')) if res.get(k))
        itens.append(f'<li class="pv2-tram-etapa is-resultado"><p class="pv2-tram-quem">Resultado</p>'
                     f'<p class="pv2-tram-titulo">{preenche(res.get("titulo", "A decisão fica registrada no processo"), ctx)}</p>'
                     f'<div class="pv2-tram-ramos">{ramos}</div></li>')
    return ('<section aria-labelledby="t-tramitacao" class="article-section pv2-tramitacao" id="tramitacao">'
            '<h2 id="t-tramitacao">Depois de enviar: por onde o pedido passa</h2>'
            f'<ol class="pv2-tram">{"".join(itens)}</ol>'
            '<p class="pv2-tram-mais">Para consultar o andamento e ler a decisão, veja '
            '<a href="sei-acompanhar-processo.html">como acompanhar um processo no SEI</a>.</p></section>')


def cenario(p, ctx, numeros):
    """Dados do treino deste procedimento no simulador (guias/simulador-sei.html?procedimento=…)."""
    s = p['simulador']
    texto = lambda t: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip()
    return {
        'nome': p['nome'],
        'guia': p['arquivo'],
        'tipo': ctx['tipo_processo'],
        'especificacao': ctx['especificacao'],
        'solicito': ctx['solicito'],
        'solicitoTexto': ctx['solicito_texto'] if ctx['outro'] else '',
        'detalhada': preenche(s['exemplo_detalhada'].strip('\n'), ctx),
        'anexos': [{'complemento': a['complemento'], 'arquivo': a.get('arquivo_exemplo', 'documento-exemplo.pdf')}
                   for a in p.get('anexos', [])],
        'passos': {k: numeros[k] for k in ('especificacao', 'nivel-acesso', 'requerimento', 'salvar', 'anexar', 'peticionar')
                   if k in numeros},
        'formato': texto(p['anexos'][0]['formato']) if p.get('anexos') and p['anexos'][0].get('formato') else '',
    }


SIMULADOR = GUIAS / 'simulador-sei.html'
MARCA_CENARIOS = re.compile(r'(/\* cenarios:inicio[^*]*\*/\n).*?(\n/\* cenarios:fim \*/)', re.S)


def simulador_com(cenarios):
    """Devolve o HTML do simulador com os cenários atualizados (ou None se o arquivo não existir)."""
    if not SIMULADOR.exists():
        return None
    atual = SIMULADOR.read_text(encoding='utf-8')
    if not MARCA_CENARIOS.search(atual):
        raise Erro('simulador-sei.html sem os marcadores "cenarios:inicio" e "cenarios:fim"')
    dados = json.dumps(cenarios, ensure_ascii=False, indent=1, sort_keys=True).replace('</', '<\\/')
    return atual, MARCA_CENARIOS.sub(lambda m: m.group(1) + 'const CENARIOS=' + dados + ';' + m.group(2), atual)



# ---------------------------------------------------------------- página
def gera(nome):
    dados_toml = PASTA / 'procedimentos' / f'{nome}.toml'
    p = tomllib.loads(dados_toml.read_text(encoding='utf-8'))
    p['_nome'] = nome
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
    html_passos = [telas_vivas(h, ctx) for h in html_passos]
    cartoes = [telas_vivas(c, ctx) for c in cartoes]

    # ----- topo
    botoes = ''.join(link(preenche(b['texto'], ctx), b.get('url', SEI_URL),
                          'button button-primary' if b.get('principal') else 'button button-secondary')
                     for b in p.get('botoes', []))
    if ctx['simulador']:
        botoes += link('Praticar no simulador', ctx['simulador_url'], 'button button-secondary pv2-botao-treino')
    ficha = ficha_html(p.get('ficha', []), ctx)
    tramitacao = tramitacao_html(p, ctx)

    # ----- índice
    def secoes(trecho):
        return [(i, t) for i, _n, t in re.findall(
            r'<section[^>]*\bid="([^"]+)"[^>]*>\s*(?:<p class="eyebrow">[^<]*</p>)?\s*<h([23])[^>]*>(.*?)</h\2>', trecho, re.S)]
    def li(href, texto, extra=''):
        return f'<li{extra}><a href="#{href}">{re.sub(r"<[^>]+>", "", texto)}</a></li>'
    comece = [li(f['id'], preenche(f['titulo'], ctx)) for f in p.get('ficha', []) if f.get('id')]
    comece += [li(i, t) for i, t in secoes(partes.get('destaque', ''))]
    comece += [li(i, t) for i, t in secoes(partes.get('contexto', ''))]
    comece += [li(f'fase-{i}', f'Fase {i}: {nome_fase[f][0]}') for i, f in enumerate(fases_usadas, start=1)]
    lista_passos = [li(f'passo-{i}', f'Passo {i}: {t}') for i, (_k, t, _f, _c) in enumerate(passos, start=1)]
    depois = [li('conferencia', 'Conferência final')]
    depois += [li(i, t) for i, t in secoes(tramitacao)]
    depois += [li(i, t) for i, t in secoes(partes.get('depois', ''))]
    for c in cartoes:
        m = re.search(r'<details([^>]*)\bid="([^"]+)"[^>]*><summary>.*?<strong>(.*?)</strong>', c, re.S)
        ap = re.search(r'data-aparelho="(\w+)"', m.group(1)) if m else None
        if m:
            depois.append(li(m.group(2), m.group(3), f' data-aparelho="{ap.group(1)}"' if ap else ''))
    sobre = [li(i, t) for i, t in secoes(partes.get('sobre', ''))]
    sobre += [li(i, t) for i, t in secoes(partes.get('faq', ''))]
    sobre += [li(i, t) for i, t in secoes(partes.get('contatos', ''))]
    sobre_html = ''
    if partes.get('sobre') or partes.get('faq'):
        sobre_html = ('<section aria-labelledby="t-sobre" class="pv2-sobre" id="sobre"><div class="pv2-sobre-topo">'
                      f'<p class="eyebrow">Complemento do passo a passo</p><h2 id="t-sobre">{ctx["sobre_titulo"]}</h2>'
                      f'<p class="pv2-lead">{ctx["sobre_lead"]}</p></div>{partes.get("sobre", "")}{partes.get("faq", "")}</section>')
    grupos = [('Comece aqui', comece), ('Passo a passo', lista_passos), ('Depois dos passos', depois),
              (ctx['sobre_titulo'] if sobre_html else 'Mais informações', sobre)]
    indice = ''.join(f'<div class="pv2-indice-grupo"><h3>{g}</h3><ul>{"".join(itens)}</ul></div>' for g, itens in grupos if itens)

    pagina_ctx = dict(ctx)
    pagina_ctx.update(
        ficha_html=ficha, botoes_html=botoes, fases_html=fases_html, icone_procedimento=icone('documento'),
        destaque=partes.get('destaque', ''), contexto=partes.get('contexto', ''), passos_html='\n'.join(html_passos), conferencia_html=conferencia,
        depois=partes.get('depois', ''), problemas_html='\n'.join(cartoes), sobre_html=sobre_html,
        tramitacao_html=tramitacao,
        contatos=partes.get('contatos', ''), indice_html=indice, total_fases=len(fases_usadas),
        aviso_gerado='Página gerada por ferramentas/guias-especificos/gerar.py a partir de procedimentos/' + nome +
                     '.toml e .html e do modelo comum. Não edite aqui: edite a fonte e gere de novo.')
    for chave in ('titulo', 'titulo_pagina', 'descricao', 'lead', 'atualizacao', 'arquivo', 'nome'):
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
    return p['arquivo'], saida, (cenario(p, ctx, numeros) if ctx['simulador'] else None)


def main(args):
    conferir = '--conferir' in args
    nomes = [a for a in args if not a.startswith('--')] or sorted(f.stem for f in (PASTA / 'procedimentos').glob('*.toml'))
    desatualizadas = []
    cenarios = {}
    for nome in sorted(f.stem for f in (PASTA / 'procedimentos').glob('*.toml')):
        try:
            arquivo, saida, cen = gera(nome)
        except Erro as e:
            sys.exit(f'{nome}: {e}')
        if cen:
            cenarios[nome] = cen
        if nome not in nomes:
            continue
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
    try:
        sim = simulador_com(cenarios)
    except Erro as e:
        sys.exit(str(e))
    if sim and sim[0] != sim[1]:
        if conferir:
            desatualizadas.append(SIMULADOR.name)
        else:
            SIMULADOR.write_text(sim[1], encoding='utf-8')
            print(f'{SIMULADOR.name}: casos do simulador atualizados.')
    if conferir:
        if desatualizadas:
            sys.exit('Páginas desatualizadas (rode o gerador): ' + ', '.join(desatualizadas))
        print('Todas as páginas geradas estão atualizadas.')


if __name__ == '__main__':
    main(sys.argv[1:])
