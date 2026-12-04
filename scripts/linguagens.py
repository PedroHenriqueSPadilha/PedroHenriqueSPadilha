"""Gera o card de linguagens a partir dos repositórios públicos (roda na Action da cobrinha).

    python scripts/linguagens.py dist/linguagens.svg

Soma os bytes de código que o GitHub detecta em cada repositório próprio (sem forks e sem
este repositório de perfil). Usa GITHUB_TOKEN se existir, para não esbarrar no limite da API.
"""

import json
import os
import sys
import urllib.request

USUARIO = "PedroHenriqueSPadilha"
MAXIMO = 6

CORES = {  # cores do GitHub Linguist
    "TypeScript": "#3178C6", "JavaScript": "#F1E05A", "Python": "#3572A5", "CSS": "#663399",
    "HTML": "#E34C26", "SCSS": "#C6538C", "Shell": "#89E051", "Dockerfile": "#384D54",
    "PLpgSQL": "#336790", "Java": "#B07219", "C#": "#178600", "PHP": "#4F5D95",
}
OUTRAS = "#4A4F5A"


def api(caminho: str):
    req = urllib.request.Request(f"https://api.github.com{caminho}", headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    return json.load(urllib.request.urlopen(req))


def somar_linguagens() -> list[tuple[str, int]]:
    total: dict[str, int] = {}
    for repo in api(f"/users/{USUARIO}/repos?per_page=100&type=owner"):
        if repo["fork"] or repo["name"] == USUARIO:
            continue
        for linguagem, bytes_ in api(f"/repos/{USUARIO}/{repo['name']}/languages").items():
            total[linguagem] = total.get(linguagem, 0) + bytes_
    ordem = sorted(total.items(), key=lambda par: -par[1])
    if len(ordem) > MAXIMO:
        ordem = ordem[: MAXIMO - 1] + [("Outras", sum(b for _, b in ordem[MAXIMO - 1 :]))]
    return ordem


def desenhar(linguagens: list[tuple[str, int]]) -> str:
    largura, x0, x1 = 1000, 40, 960
    soma = sum(b for _, b in linguagens)
    fonte = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

    barra, x = [], float(x0)
    for nome, bytes_ in linguagens:
        w = (x1 - x0) * bytes_ / soma
        barra.append(f'<rect x="{x:.2f}" y="62" width="{w:.2f}" height="10" fill="{CORES.get(nome, OUTRAS)}"/>')
        x += w

    legenda = []
    for i, (nome, bytes_) in enumerate(linguagens):
        cx = x0 + (i % 3) * 310
        cy = 106 + (i // 3) * 30
        pct = f"{100 * bytes_ / soma:.1f}".replace(".", ",")
        legenda.append(
            f'<circle cx="{cx + 5}" cy="{cy - 5}" r="5" fill="{CORES.get(nome, OUTRAS)}"/>'
            f'<text x="{cx + 18}" y="{cy}" fill="#E6E6E6" font-size="15">{nome}'
            f'<tspan fill="#8A93A6"> {pct}%</tspan></text>'
        )

    linhas = (len(linguagens) + 2) // 3
    altura = 106 + (linhas - 1) * 30 + 28
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" width="{largura}" height="{altura}" role="img" aria-label="Linguagens nos meus repositórios">
<defs><clipPath id="b"><rect x="{x0}" y="62" width="{x1 - x0}" height="10" rx="5"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" rx="18" fill="#0B0B0C" stroke="#1E1E1E"/>
<g font-family="{fonte}">
<text x="{x0}" y="40" fill="#F2F2F2" font-size="17" font-weight="600">Linguagens nos meus repositórios</text>
<g clip-path="url(#b)">{"".join(barra)}</g>
{"".join(legenda)}
</g>
</svg>
"""


if __name__ == "__main__":
    destino = sys.argv[1] if len(sys.argv) > 1 else "dist/linguagens.svg"
    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
    langs = somar_linguagens()
    with open(destino, "w", encoding="utf-8") as f:
        f.write(desenhar(langs))
    print(destino, langs)
