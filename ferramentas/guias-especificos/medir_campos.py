"""Mede onde ficam os textos neutros das capturas ("Nome do procedimento", "Nome do documento") e grava
modelo/campos.json, que o gerador usa para escrever, por cima da imagem, o valor de cada procedimento.

Rodar só quando uma captura mudar (precisa de numpy, Pillow e opencv-python; o gerador não precisa):
    python3 ferramentas/guias-especificos/medir_campos.py
Depois, gere as páginas de novo e confira as telas com o texto por cima.

Como mede: um "molde" com as palavras "Nome do" é recortado de uma captura de referência (caixa em MOLDES) e
procurado em cada imagem da lista IMAGENS. A partir dele, o texto neutro inteiro é medido (onde começa, onde termina,
linha de base), com o tamanho da letra, a cor do texto e a cor do fundo.
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFont

PASTA = Path(__file__).resolve().parent
MEDIA = PASTA.parent.parent / 'guias' / 'assets' / 'sei' / 'media'
FONTES = {  # métricas parecidas com as do SEI (Arial e Times), só para estimar o tamanho da letra
    'sans': '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
}

# molde: (captura de referência, caixa que contém só "Nome do", cor do texto, fonte, peso)
MOLDES = {
    'pc-sans': ('sei-pc-04-especificacao-cidade', (44, 96, 117, 117), 'escuro', 'sans', 400),
    'cel-sans': ('sei-cel-04-especificacao-cidade', (55, 512, 128, 533), 'escuro', 'sans', 400),
    'cel-sans-anexo': ('sei-cel-09-complemento', (74, 225, 147, 242), 'escuro', 'sans', 400),
    'pc-laranja': ('sei-pc-06-solicito-outro', (560, 219, 639, 238), 'laranja', 'serif', 700),
    'cel-laranja': ('sei-cel-06-solicito-outro', (212, 228, 302, 250), 'laranja', 'serif', 700),
    'pc-tabela': ('sei-pc-09-tabela-um-documento', (540, 84, 613, 101), 'escuro', 'sans', 400),
}

# imagem: [(molde, valor do procedimento, alinhamento, texto que fica antes)]
IMAGENS = {
    'sei-pc-04-especificacao-cidade': [('pc-sans', 'especificacao', 'esquerda', '')],
    'sei-cel-04-especificacao-cidade': [('cel-sans', 'especificacao', 'esquerda', '')],
    'sei-pc-06-solicito-outro': [('pc-laranja', 'solicito', 'esquerda', '')],
    'sei-pc-06-especificacao-detalhada': [('pc-laranja', 'solicito', 'esquerda', '')],
    'sei-cel-06-solicito-outro': [('cel-laranja', 'solicito', 'esquerda', '')],
    'sei-pc-09-complemento': [('pc-sans', 'complemento', 'esquerda', '')],
    'sei-pc-09-nivel-hipotese-anexo': [('pc-sans', 'complemento', 'esquerda', '')],
    'sei-pc-09-conferencia': [('pc-sans', 'complemento', 'esquerda', '')],
    'sei-pc-09-campos-conferidos': [('pc-sans', 'complemento', 'esquerda', '')],
    'sei-pc-09-arquivo-adicionar': [('pc-sans', 'complemento', 'esquerda', '')],
    'sei-cel-09-complemento': [('cel-sans-anexo', 'complemento', 'esquerda', '')],
    'sei-cel-09-nivel-hipotese-anexo': [('cel-sans-anexo', 'complemento', 'esquerda', '')],
    'sei-cel-09-digitalizado-conferencia': [('cel-sans-anexo', 'complemento', 'esquerda', '')],
    'sei-cel-09-campos-conferidos': [('cel-sans-anexo', 'complemento', 'esquerda', '')],
    'sei-cel-09-arquivo-adicionar': [('cel-sans-anexo', 'complemento', 'esquerda', '')],
    # na tabela, a coluna Documento mostra "Anexo Nome do documento" centralizado
    'sei-pc-09-tabela-um-documento': [('pc-tabela', 'complemento', 'centro', 'Anexo ')],
}


def rgb(nome):
    return np.array(Image.open(MEDIA / f'{nome}.webp').convert('RGB')).astype(int)


def tinta(a, modo):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    if modo == 'laranja':
        return (R > 140) & (R - B > 70) & (G > 50) & (G < 175) & (G - B > 30)
    return (R + G + B < 480) & (abs(R - B) < 60)


def hexa(c):
    return '#%02x%02x%02x' % tuple(int(round(v)) for v in c)


def moldes():
    saida = {}
    for chave, (img, (x0, y0, x1, y1), modo, fonte, peso) in MOLDES.items():
        a = rgb(img)
        m = tinta(a[y0:y1, x0:x1], modo)
        ys, xs = np.where(m)
        caixa = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
        largura = caixa[2] - caixa[0]
        f = None
        for t in np.arange(10, 30, 0.25):  # tamanho cuja largura de "Nome do" bate com a da captura
            if ImageFont.truetype(FONTES[fonte], float(t)).getlength('Nome do') >= largura:
                f = float(t)
                break
        cinza = cv2.cvtColor(np.uint8(a), cv2.COLOR_RGB2GRAY)
        bx0, by0, bx1, by1 = caixa
        px = a[y0:y1, x0:x1][m]  # cor do miolo das letras (sem o contorno suavizado)
        forca = (px[:, 0] - px[:, 2]) if modo == 'laranja' else -px.sum(1)
        cor = np.median(px[forca >= np.percentile(forca, 75)], axis=0)
        saida[chave] = dict(molde=cinza[by0 - 1:by1 + 1, bx0 - 1:bx1 + 1], modo=modo, fonte=fonte, peso=peso, fs=f,
                            cor=hexa(cor))
    return saida


def mede(nome, campos, ms):
    a = rgb(nome)
    cinza = cv2.cvtColor(np.uint8(a), cv2.COLOR_RGB2GRAY)
    altura, largura = cinza.shape
    saida = []
    for chave, valor, alinha, prefixo in campos:
        mo = ms[chave]
        r = cv2.matchTemplate(cinza, mo['molde'], cv2.TM_CCOEFF_NORMED)
        _, nota, _, (mx, my) = cv2.minMaxLoc(r)
        if nota < 0.8:
            raise SystemExit(f'{nome}: "Nome do" não encontrado (nota {nota:.2f}); ajuste MOLDES/IMAGENS')
        h, w = mo['molde'].shape
        y0, y1 = my, my + h
        m = tinta(a[y0:y1], mo['modo'])
        colunas = m.any(0)
        # o texto neutro vai de "Nome" até o fim da última palavra (para num vão maior que 1,2 × tamanho da letra)
        x_ini, x_fim, vao = mx + 1, mx + w - 1, 0
        for x in range(mx + w - 1, largura):
            if colunas[x]:
                x_fim, vao = x + 1, 0
            else:
                vao += 1
                if vao > 1.2 * mo['fs']:
                    break
        if prefixo:  # inclui a palavra antes ("Anexo ") na área coberta
            vao = 0
            for x in range(mx, 0, -1):
                if colunas[x]:
                    x_ini, vao = x, 0
                else:
                    vao += 1
                    if vao > 0.6 * mo['fs']:
                        break
        linhas = np.where(m[:, mx:mx + w].any(1))[0]
        base = y0 + linhas.max() + 1  # "Nome do" não tem letras que descem: o fim da tinta é a linha de base
        bloco = a[y0:y1, x_ini:x_fim].reshape(-1, 3)
        lum = bloco.sum(1)
        fundo = np.median(bloco[lum >= np.percentile(lum, 85)], axis=0)
        saida.append(dict(valor=valor, alinha=alinha, prefixo=prefixo, x=int(x_ini), x1=int(x_fim), base=int(base),
                          fs=mo['fs'], fonte=mo['fonte'], peso=mo['peso'], cor=mo['cor'], fundo=hexa(fundo),
                          aparelho='celular' if nome.startswith('sei-cel') else 'computador', nota=round(float(nota), 3)))
    return dict(largura=largura, altura=altura, campos=saida)


def main():
    ms = moldes()
    dados = {f'{n}.webp': mede(n, c, ms) for n, c in IMAGENS.items()}
    destino = PASTA / 'modelo' / 'campos.json'
    destino.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    for n, d in dados.items():
        for c in d['campos']:
            print(f"{n}: {c['valor']} x={c['x']}–{c['x1']} base={c['base']} letra={c['fs']}px nota={c['nota']}")
    print(f'{destino.relative_to(PASTA.parent.parent)}: {len(dados)} imagens.')


if __name__ == '__main__':
    main()
