"""Сборка комплекта ЕГЭ-2027: src.html -> ege2027.html -> PDF + проверка переполнения страниц."""
import re, sys, pathlib, subprocess

D = pathlib.Path(__file__).parent

def graph(f, xr, yr, u=11, line=None, pts=(), x0=None, label="y = f(x)"):
    x1, x2 = xr; y1, y2 = yr
    W, H = (x2 - x1) * u, (y2 - y1) * u
    X = lambda x: (x - x1) * u
    Y = lambda y: (y2 - y) * u
    s = [f'<svg viewBox="-4 -4 {W+8} {H+8}" width="{(W+8)*0.75:.0f}" height="{(H+8)*0.75:.0f}" xmlns="http://www.w3.org/2000/svg" font-family="Inter" font-size="8">']
    for x in range(x1, x2 + 1):
        s.append(f'<line x1="{X(x)}" y1="0" x2="{X(x)}" y2="{H}" stroke="#bbb" stroke-width="0.5"/>')
    for y in range(y1, y2 + 1):
        s.append(f'<line x1="0" y1="{Y(y)}" x2="{W}" y2="{Y(y)}" stroke="#bbb" stroke-width="0.5"/>')
    s.append(f'<line x1="0" y1="{Y(0)}" x2="{W}" y2="{Y(0)}" stroke="#000" stroke-width="1"/>')
    s.append(f'<line x1="{X(0)}" y1="0" x2="{X(0)}" y2="{H}" stroke="#000" stroke-width="1"/>')
    s.append(f'<text x="{W-6}" y="{Y(0)+9}">x</text><text x="{X(0)+3}" y="8">y</text>')
    s.append(f'<text x="{X(1)-3}" y="{Y(0)+9}">1</text><text x="{X(0)-7}" y="{Y(1)+3}">1</text><text x="{X(0)-7}" y="{Y(0)+9}">0</text>')
    def poly(fn, col, w):
        p = []
        n = 400
        for i in range(n + 1):
            x = x1 + (x2 - x1) * i / n
            y = fn(x)
            if y1 - 0.5 <= y <= y2 + 0.5:
                p.append(f"{X(x):.1f},{Y(max(min(y, y2), y1)):.1f}")
        s.append(f'<polyline points="{" ".join(p)}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    poly(f, "#1a56b0", 1.6)
    if line:
        poly(line, "#000", 1.1)
    for (px, py) in pts:
        s.append(f'<circle cx="{X(px)}" cy="{Y(py)}" r="2" fill="#000"/>')
    if x0 is not None:
        s.append(f'<line x1="{X(x0)}" y1="{Y(0)}" x2="{X(x0)}" y2="{Y(f(x0))}" stroke="#000" stroke-dasharray="2,1.5" stroke-width="0.8"/>')
        s.append(f'<circle cx="{X(x0)}" cy="{Y(f(x0))}" r="2" fill="#000"/>')
        s.append(f'<text x="{X(x0)-4}" y="{Y(0)+9}" font-weight="700">x₀</text>')
    s.append('</svg>')
    return "".join(s)

g1 = graph(lambda x: 3 * x * x / 16 - 1, (-3, 7), (-3, 6), line=lambda x: 1.5 * x - 4, x0=4, u=15)
g2 = graph(lambda x: x * x - 4 * x + 3, (-2, 6), (-2, 5), pts=[(0, 3), (1, 0), (2, -1), (3, 0), (4, 3)], u=15)

for src, html_out, pdf in [("src.html", "ege2027.html", "EGE-2027-intensiv.pdf"), ("src-dop.html", "ege2027-dop.html", "EGE-2027-dop-praktika.pdf")]:
    src_p = D / src
    if not src_p.exists():
        continue
    h = src_p.read_text(encoding="utf-8")
    if h.startswith("<!--HEAD-->"):
        main = (D / "src.html").read_text(encoding="utf-8")
        head = main[:main.index("<body>") + 6].replace("ЕГЭ 2027 — интенсив", "ЕГЭ 2027 — доп. практика")
        h = head + h[len("<!--HEAD-->"):]
    (D / html_out).write_text(h.replace("<!--G1-->", g1).replace("<!--G2-->", g2), encoding="utf-8")
    print("==", pdf)
    subprocess.run(["node", str(D / "render.js"), str(D / html_out), str(D / pdf)], check=True)
    info = subprocess.run(["pdfinfo", str(D / pdf)], capture_output=True, text=True).stdout
    print([l for l in info.splitlines() if l.startswith("Pages")])
