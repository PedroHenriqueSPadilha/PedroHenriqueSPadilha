"""Gera assets/cabecalho.svg: nome + frases digitadas em loop, com as fontes embutidas.

    pip install fonttools brotli
    python scripts/gerar_cabecalho.py

As fontes (Space Grotesk e JetBrains Mono, licença OFL) são baixadas do repositório do
Google Fonts e reduzidas só aos caracteres usados. A animação é SMIL, que o GitHub mostra
mesmo com o SVG servido como imagem.
"""

import base64
import io
import pathlib
import urllib.request

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "assets" / "cabecalho.svg"

FONTES = {
    "grotesk": "https://github.com/google/fonts/raw/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
    "mono": "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}

NOME = "Pedro Henrique"
PROMPT = "~ $ "
FRASES = [
    "desenvolvedor full stack",
    "react · next.js · node.js · typescript",
    "python · postgresql · docker",
    "fazendo projeto pra aprender na prática",
]

LARGURA, ALTURA = 1000, 250
X0, Y_NOME, Y_FRASE = 64, 128, 180
# 25 px dá avanço inteiro (15 px) na JetBrains Mono. Com avanço fracionado, o Chrome no
# Linux arredonda cada letra para pixel inteiro e o corte da digitação sai torto.
TAM_NOME, TAM_FRASE = 58, 25

DESTAQUE = "#F2683C"  # o laranja dos dois projetos
DIGITA, APAGA = 0.065, 0.03  # segundos por caractere
SEGURA, PAUSA = 2.2, 0.35


def fonte_embutida(chave: str, peso: int, texto: str) -> tuple[str, float]:
    """Fonte reduzida em woff2 (base64) e o avanço do "a" em fração do em."""
    dados = urllib.request.urlopen(FONTES[chave]).read()
    fonte = TTFont(io.BytesIO(dados))
    fonte = instancer.instantiateVariableFont(fonte, {"wght": peso})
    avanco = fonte["hmtx"]["a"][0] / fonte["head"].unitsPerEm
    opcoes = subset.Options()
    opcoes.flavor = "woff2"
    opcoes.layout_features = []
    sub = subset.Subsetter(opcoes)
    sub.populate(text=texto)
    sub.subset(fonte)
    buf = io.BytesIO()
    fonte.flavor = "woff2"
    fonte.save(buf)
    return base64.b64encode(buf.getvalue()).decode(), avanco


def foguete(x_pad: float, y_pad: float, ciclo: float = 7.0) -> str:
    """Foguetinho descendo e pousando na plataforma, em loop (aceno ao Pouso Neural)."""
    pouso, fim_espera, sumiu = 0.62, 0.86, 0.94
    tempo = f'dur="{ciclo}s" repeatCount="indefinite"'
    return f"""
<g opacity="0.9">
<line x1="{x_pad - 110}" y1="{y_pad + 4.5}" x2="{x_pad + 110}" y2="{y_pad + 4.5}" stroke="#1E1E1E"/>
<rect x="{x_pad - 34}" y="{y_pad}" width="68" height="4" rx="2" fill="#2B2F36"/>
<circle cx="{x_pad - 31}" cy="{y_pad - 3}" r="2.2" fill="{DESTAQUE}"><animate attributeName="opacity" values="1;0.25;1" dur="1.4s" repeatCount="indefinite"/></circle>
<circle cx="{x_pad + 31}" cy="{y_pad - 3}" r="2.2" fill="{DESTAQUE}"><animate attributeName="opacity" values="0.25;1;0.25" dur="1.4s" repeatCount="indefinite"/></circle>
</g>
<g fill="#8A93A6" opacity="0">
<animate attributeName="opacity" {tempo} keyTimes="0;{pouso};{pouso + 0.05};{pouso + 0.16};1" values="0;0;0.35;0;0"/>
<circle cx="{x_pad - 14}" cy="{y_pad - 2}" r="0"><animate attributeName="r" {tempo} keyTimes="0;{pouso};{pouso + 0.16};1" values="0;0;11;11"/></circle>
<circle cx="{x_pad + 14}" cy="{y_pad - 2}" r="0"><animate attributeName="r" {tempo} keyTimes="0;{pouso};{pouso + 0.16};1" values="0;0;11;11"/></circle>
</g>
<g opacity="0">
<animate attributeName="opacity" {tempo} keyTimes="0;0.05;{fim_espera};{sumiu};1" values="0;1;1;0;0"/>
<g>
<animateTransform attributeName="transform" type="translate" {tempo} calcMode="spline" keyTimes="0;{pouso};1" values="{x_pad + 46} 6;{x_pad} {y_pad};{x_pad} {y_pad}" keySplines="0.12 0.6 0.3 1;0 0 1 1"/>
<g>
<animateTransform attributeName="transform" type="rotate" {tempo} calcMode="spline" keyTimes="0;0.5;1" values="18 0 -26;0 0 -26;0 0 -26" keySplines="0.3 0.6 0.4 1;0 0 1 1"/>
<g transform="translate(0,-5)">
<animate attributeName="opacity" {tempo} keyTimes="0;{pouso - 0.02};{pouso + 0.005};1" values="1;1;0;0"/>
<g><animateTransform attributeName="transform" type="scale" values="1 1;0.85 1.3;1 0.9;0.9 1.15;1 1" dur="0.32s" repeatCount="indefinite"/>
<path d="M-4.5,0 Q0,22 4.5,0 Z" fill="{DESTAQUE}"/><path d="M-2.2,0 Q0,10 2.2,0 Z" fill="#FFD9BF"/></g>
</g>
<path d="M-6,-8 L-11.5,0 M6,-8 L11.5,0" stroke="#8A93A6" stroke-width="1.6" stroke-linecap="round"/>
<path d="M-7,-20 L-13,-8 L-13,-3 L-7,-9 Z M7,-20 L13,-8 L13,-3 L7,-9 Z" fill="{DESTAQUE}"/>
<rect x="-4" y="-9" width="8" height="4" rx="1" fill="#4A4F5A"/>
<path d="M-7,-8 L-7,-33 Q-7,-46 0,-53 Q7,-46 7,-33 L7,-8 Z" fill="#E6E6E6"/>
<circle cy="-32" r="3.2" fill="#0B0B0C" stroke="#8A93A6" stroke-width="1.2"/>
</g>
</g>
</g>
"""


def linha_do_tempo():
    """Lista de (segundo, frase, caracteres visíveis) e a duração total do ciclo."""
    eventos, t = [], 0.0
    for i, frase in enumerate(FRASES):
        for n in range(1, len(frase) + 1):
            eventos.append((t, i, n))
            t += DIGITA
        t += SEGURA
        for n in range(len(frase) - 1, -1, -1):
            eventos.append((t, i, n))
            t += APAGA
        t += PAUSA
    return eventos, t


def main() -> None:
    caracteres = set(NOME) | set(PROMPT) | set("".join(FRASES)) | {"\u00a0"}
    grotesk, _ = fonte_embutida("grotesk", 700, NOME)
    mono, avanco_mono = fonte_embutida("mono", 400, "".join(sorted(caracteres)))

    passo = TAM_FRASE * avanco_mono  # fonte monoespaçada: toda letra tem o mesmo avanço
    x_frase = X0 + len(PROMPT) * passo
    eventos, total = linha_do_tempo()

    def tempos(valores):
        chaves = ";".join(f"{t / total:.5f}" for t, _ in valores)
        vals = ";".join(f"{v:.2f}" for _, v in valores)
        return chaves, vals

    recortes, textos = [], []
    for i, frase in enumerate(FRASES):
        valores = [(0.0, 0.0)]
        for t, j, n in eventos:
            if j == i:
                valores.append((t, n * passo))
            elif valores[-1][1] != 0.0:
                valores.append((t, 0.0))
        if valores[1][0] == 0.0:
            valores = valores[1:]
        chaves, vals = tempos(valores)
        recortes.append(
            f'<clipPath id="c{i}"><rect x="{x_frase:.2f}" y="{Y_FRASE - 30}" height="44" width="0">'
            f'<animate attributeName="width" dur="{total:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{chaves}" values="{vals}"/></rect></clipPath>'
        )
        textos.append(
            f'<text x="{x_frase:.2f}" y="{Y_FRASE}" class="frase" clip-path="url(#c{i})">{frase}</text>'
        )

    folga = 3  # o cursor não encosta na última letra
    cursor = [(0.0, x_frase + folga)] + [(t, x_frase + n * passo + folga) for t, _, n in eventos]
    if cursor[1][0] == 0.0:
        cursor = cursor[1:]
    chaves, vals = tempos(cursor)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGURA} {ALTURA}" width="{LARGURA}" height="{ALTURA}" role="img" aria-labelledby="t">
<title id="t">Pedro Henrique, desenvolvedor full stack</title>
<defs>
<style>
@font-face{{font-family:"G";src:url(data:font/woff2;base64,{grotesk}) format("woff2");}}
@font-face{{font-family:"M";src:url(data:font/woff2;base64,{mono}) format("woff2");}}
.nome{{font-family:"G",sans-serif;font-size:{TAM_NOME}px;fill:#F2F2F2;letter-spacing:-1px;}}
.frase,.prompt{{font-family:"M",monospace;font-size:{TAM_FRASE}px;}}
.frase{{fill:#8A93A6;}}
.prompt{{fill:#4A4F5A;}}
</style>
<pattern id="pontos" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#FFFFFF" fill-opacity="0.045"/></pattern>
<radialGradient id="brilho" cx="0.82" cy="0.1" r="0.75"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.07"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<clipPath id="cartao"><rect width="{LARGURA}" height="{ALTURA}" rx="18"/></clipPath>
{"".join(recortes)}
</defs>
<g clip-path="url(#cartao)">
<rect width="{LARGURA}" height="{ALTURA}" fill="#0B0B0C"/>
<rect width="{LARGURA}" height="{ALTURA}" fill="url(#pontos)"/>
<rect width="{LARGURA}" height="{ALTURA}" fill="url(#brilho)"/>
</g>
<rect x="0.5" y="0.5" width="{LARGURA - 1}" height="{ALTURA - 1}" rx="18" fill="none" stroke="#1E1E1E"/>
<text x="{X0}" y="{Y_NOME}" class="nome">{NOME}</text>
<text x="{X0}" y="{Y_FRASE}" class="prompt">{PROMPT.replace(" ", "&#160;")}</text>
{"".join(textos)}
{foguete(860, 208)}
<rect y="{Y_FRASE - 21}" width="{passo * 0.55:.2f}" height="27" fill="{DESTAQUE}">
<animate attributeName="x" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{chaves}" values="{vals}"/>
<animate attributeName="opacity" dur="1.05s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;0.55" values="1;0"/>
</rect>
</svg>
"""
    SAIDA.write_text(svg, encoding="utf-8")
    print(f"{SAIDA} ({len(svg) / 1024:.1f} KB, ciclo de {total:.1f}s)")


if __name__ == "__main__":
    main()
