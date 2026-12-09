"""Celdas markdown del cuaderno -> cuerpo.tex (sin código). Uso: python3 nb2tex.py cuaderno.ipynb salida.tex"""
import json, re, sys

FIX = [  # referencias al código/cuaderno que no van en el informe
    (", el mismo orden que usa el código.", "."),
    ("En el cuaderno se calcula numéricamente como", "Numéricamente se calcula como"),
    ("con `expm(logm(D)/m)` y $m=2n$", "con $m=2n$"),
    ("En el código, esas entradas", "Cuando eso ocurre, esas entradas"),
    (", incluido más abajo en la celda que escribe `alineamiento.fasta`", ""),
    (" en el archivo `alineamiento_mitocondrial_completo.fasta`, que debe estar en la misma carpeta que el cuaderno", ""),
    ("(`N` en el humano)", "(N en el humano)"),
    (" Esta celda tarda alrededor de dos minutos.", ""),
    ("Cargamos ambos multifasta en diccionarios y construimos", "Se leen ambos alineamientos y se construyen"),
    ("La celda informa la mayor diferencia", "Se reporta la mayor diferencia"),
    ("(Figura 1 y tabla de la celda siguiente)", "(Figura 1)"),
    # tablas que son salidas de celdas de código: en el informe no existen o están justo debajo
    ("(Figura 3; tabla de la sección 4.8)", "(Figura 3)"),
    (" La tabla de la sección 4.8 tiene los valores numéricos.", ""),
    ("(Figura 5; tabla de la sección 4.9)", "(Figura 5)"),
    ("**Lo obtenido** (tabla de la sección 4.3):", "**Lo obtenido:**"),
    ("(± 0,0006)", "(±0,0006)"),
]
FIX_RE = [(r"completa, (\$\\hat n=\\arg\\max_n[^$]+\$), con", r"completa, $\1$ con"),(r"que el informe, \$\\hat D=\$\s*`matriz_m_pasos\(N\)`", r"$\\hat D$ de la sección 4.4")]

FIGS = [  # (texto del párrafo tras el cual va la figura, archivo, pie)
    ("(Figura 1)", "figura1.png", r"Distribución estacionaria $\pi$ de la matriz consenso (barras) frente a la uniforme $1/4$ (línea discontinua) y a la composición observada, media de las 6 especies (rombos)."),
    ("En la Figura 2, los puntos observados", "figura2.png", r"Identidad con el humano en función del tiempo de divergencia: curva esperada del modelo $p(2t/\Delta t)$, intervalos predictivos del 95\,\% de la simulación e identidades observadas, para el gen MT-CYB y la mitocondria completa."),
    ("(estimador por identidad, dejando la especie fuera", "figura3.png", r"Tiempos estimados dejando cada especie fuera frente a los tiempos de TimeTree, por identidad ($\pm1{,}96$ DE de muestreo) y por máxima verosimilitud. La línea discontinua es $\hat t=t$."),
    ("La Figura 4 compara, para cada especie", "figura4.png", r"Tiempo de divergencia estimado frente al tiempo de TimeTree: datos reales calibrando con la matriz consenso (círculos) y dejando la especie fuera (cuadrados), y media e intervalo predictivo del 95\,\% de $\hat t$ en las réplicas simuladas (barras grises), para (a) el gen MT-CYB y (b) la mitocondria completa."),
    ("se degrada cerca de la saturación**:", "figura5.png", r"(a) Desviación estándar de $\hat t$ en función del tiempo verdadero: simulación (puntos) y método delta (líneas). (b) Desviación estándar relativa al tiempo verdadero (DER) y horizonte del reloj (DER $\le 10$\,\%) para el gen MT-CYB y la mitocondria completa."),
    ("las medianas se comparan sobre el mismo conjunto.)", "figura6.png", r"(a) Coeficiente de variación mediano de las probabilidades de cambio de la matriz a un paso, por especie de calibración (bootstrap original y modificado). (b) Tasa de sustitución por linaje estimada según la especie de calibración; las líneas punteadas son las tasas de la matriz consenso."),
]


def inline(s):
    math = []
    def keep(m):
        g = re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "{.}", m.group(0))  # babel spanish convierte "1.141" en "1,141" en modo matemático
        math.append(g if not g.startswith("$$") else "\n\\[" + g[2:-2].strip() + "\\]\n")
        return f"\x00{len(math)-1}\x00"
    s = re.sub(r"\$\$.+?\$\$|(?<!\\)\$.+?(?<!\\)\$", keep, s, flags=re.S)
    s = s.replace("*p*th", "\x03")  # Higham & Lin (2011): "On pth roots"

    def url(m):
        math.append(r"\url{" + m.group(0) + "}")
        return f"\x00{len(math)-1}\x00"
    s = re.sub(r"https?://[^\s<>]+?(?=[.,;)]?(?:\s|$))", url, s)
    s = re.sub(r"`([^`]+)`", lambda m: "\x01" + m.group(1) + "\x02", s)
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("~", r"$\sim$"),
                 ("→", r"$\to$"), ("…", r"\ldots{}"), ("<", r"$<$"), (">", r"$>$"), ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    s = re.sub(r'"([^"]*)"', r"``\1''", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s, flags=re.S)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\\textit{\1}", s, flags=re.S)
    s = s.replace("\x01", r"\texttt{").replace("\x02", "}").replace("\x03", r"\textit{p}th")
    return re.sub(r"\x00(\d+)\x00", lambda m: math[int(m.group(1))], s)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows if not re.fullmatch(r"\|?[\s:|-]+\|?", r.strip())]
    n = len(cells[0])
    width = [max(len(r[k]) if k < len(r) else 0 for r in cells) for k in range(n)]
    if max(width) > 45:  # texto largo: columnas que hacen salto de línea
        spec = "".join(r">{\raggedright\arraybackslash}X" if w > 45 else "l" for w in width)
        out = [r"\begin{center}\small\setstretch{1.1}", r"\begin{tabularx}{\textwidth}{" + spec + "}", r"\toprule"]
        end = [r"\bottomrule", r"\end{tabularx}", r"\end{center}"]
    else:
        out = [r"\begin{center}\small\setstretch{1.1}\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{" + "l" * n + "}", r"\toprule"]
        end = [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}\end{center}"]
    for k, r in enumerate(cells):
        out.append(" & ".join(inline(c) for c in r) + r" \\")
        if k == 0:
            out.append(r"\midrule")
    out += end
    return "\n".join(out)


WIDTH = {"figura1.png": 0.55, "figura2.png": 0.62, "figura3.png": 0.45}  # las demás (dos paneles): 0.8


def figure(fn, cap):
    return (r"\begin{figure}[!htb]\centering" + "\n" + rf"\includegraphics[width={WIDTH.get(fn, 0.8)}\textwidth]{{fig/{fn}}}" + "\n"
            + rf"\caption{{{cap}}}" + "\n" + r"\end{figure}")


ESPECIES = ["Chimpancé (6,5 Ma)", "Gorila (8,5 Ma)", "Orangután (14 Ma)", "Gibón (18,5 Ma)", "Macaco (27 Ma)"]
TABLAS = []  # (texto del párrafo tras el cual va la tabla, LaTeX); se llena en __main__ con las salidas del cuaderno


def salidas(nb, marca):
    """Tablas HTML (listas de filas de celdas) que muestra la celda de código cuyo fuente contiene `marca`."""
    celda = next(c for c in nb["cells"] if c["cell_type"] == "code" and marca in "".join(c["source"]))
    htmls = ["".join(o["data"]["text/html"]) for o in celda["outputs"] if "text/html" in o.get("data", {})]
    return [[[re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, flags=re.S)]
             for tr in re.findall(r"<tr.*?>(.*?)</tr>", re.sub(r"<style.*?</style>", "", h, flags=re.S), flags=re.S)]
            for h in htmls]


def matrices(tablas, nombres, titulo, fmt):
    """Una sola tabla con un bloque 4x4 por nombre: a la izquierda el gen, a la derecha la mitocondria."""
    assert len(tablas) == len(nombres), (len(tablas), len(nombres))
    # flotante: si no, el título queda solo al pie de la página y la tabla salta a la siguiente
    out = [r"\begin{table}[!htbp]\centering\small\setstretch{1.05}", r"\caption*{" + titulo + "}", r"\begin{tabular}{l rrrr @{\qquad} rrrr}", r"\toprule",
           r" & \multicolumn{4}{c}{MT-CYB} & \multicolumn{4}{c}{Mitocondria completa} \\",
           " & " + " & ".join("ATCG" * 2) + r" \\"]
    for nombre, t in zip(nombres, tablas):
        filas = [r for r in t if len(r) == 9 and r[0] in ("A", "T", "C", "G")]
        assert len(filas) == 4, nombre
        out += [r"\midrule", rf"\multicolumn{{9}}{{l}}{{\textit{{{nombre}}}}} \\"]
        out += [" & ".join([r[0]] + [fmt(v) for v in r[1:]]) + r" \\" for r in filas]
    return "\n".join(out + [r"\bottomrule", r"\end{tabular}", r"\end{table}"])


def blocks(text):
    """Separa en bloques: párrafos, encabezados, tablas, listas (respetando $$..$$ multilínea)."""
    lines, out, buf, kind = text.split("\n"), [], [], None
    def flush():
        nonlocal buf, kind
        if buf:
            out.append((kind, buf))
        buf, kind = [], None
    in_disp = False
    for ln in lines:
        k = ("head" if re.match(r"#+ ", ln) else "table" if ln.lstrip().startswith("|") else
             "list" if re.match(r"\s*([-*]|\d+\.)\s", ln) else "blank" if not ln.strip() else "text")
        if in_disp:
            buf.append(ln); in_disp = ln.count("$$") % 2 == 0; continue
        if k == "blank":
            flush(); continue
        if k == "head":
            flush(); out.append(("head", [ln])); continue
        if k == "text" and kind == "list":
            buf.append(ln)  # continuación de un ítem
        elif k != kind:
            flush(); kind = k; buf = [ln]
        else:
            buf.append(ln)
        if ln.count("$$") % 2 == 1:
            in_disp = True
    flush()
    return out


def lst(lines):
    items, cur = [], None  # (indent, ordered, text)
    for ln in lines:
        m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", ln)
        if m:
            cur = [len(m.group(1)), m.group(2)[0].isdigit(), m.group(3), m.group(2)]; items.append(cur)
        else:
            cur[2] += "\n" + ln.strip()
    out, stack = [], []
    for ind, ordered, txt, mark in items:
        while stack and ind < stack[-1][0]:
            out.append(r"\end{%s}" % stack.pop()[1])
        if not stack or ind > stack[-1][0]:
            env = "enumerate" if ordered else "itemize"; stack.append((ind, env))
            # una lista numerada partida por líneas en blanco sigue en su número, no vuelve a 1
            out.append(r"\begin{%s}" % env + (f"[start={mark[:-1]}]" if ordered and mark != "1." else ""))
        out.append(r"\item " + inline(txt))
    while stack:
        out.append(r"\end{%s}" % stack.pop()[1])
    return "\n".join(out)


def convert(md):
    for a, b in FIX:
        md = md.replace(a, b)
    for a, b in FIX_RE:
        md = re.sub(a, b, md)
    out = []
    for kind, ls in blocks(md):
        raw = "\n".join(ls)
        if kind == "head":
            lvl, t = re.match(r"(#+)\s+(.*)", raw).groups()
            t = re.sub(r"\.\s*$", "", t)
            cmd = {2: "section", 3: "subsection"}.get(len(lvl), "subsubsection")
            out.append(rf"\{cmd}*{{{inline(t)}}}")
        elif kind == "table":
            out.append(table(ls))
        elif kind == "list":
            out.append(lst(ls))
        elif raw.startswith(">"):
            continue
        else:
            out.append(inline(raw))
        for key, fn, cap in FIGS:
            if key in raw and kind != "head":
                out.append(figure(fn, cap))
        for key, tex in TABLAS:
            if key in raw and kind != "head":
                out.append(tex)
    tex = "\n\n".join(out)
    tex = re.sub(r"\n{2,}(?=\\\[)", "\n", tex)  # la fórmula centrada sigue el párrafo: sin salto (ni hueco de parskip) antes
    return re.sub(r"(\\\])\n{2,}(?=[a-zñáéíóú(])", r"\1\n", tex)  # ni después, si la frase continúa


if __name__ == "__main__":
    nb = json.load(open(sys.argv[1], encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown"]
    # Matrices que en el cuaderno son salidas de código: conteos N y matrices a un paso (por especie y consenso)
    conteos, raices = salidas(nb, "def contar_cambios"), salidas(nb, "def raiz_un_paso")
    assert len(conteos) == 10 and len(raices) == 7, (len(conteos), len(raices))  # N y D̂ por especie; diagnóstico, 5 raíces, consenso
    TABLAS += [
        ("se construyen las matrices $N^{(e)}$",
         matrices(conteos[0::2], ESPECIES, r"\textbf{Matrices de conteos $N^{(e)}$}, por especie comparada con el humano",
                  lambda v: f"{int(v):,}".replace(",", "."))),
        ("no requisitos teóricos.",
         matrices(raices[1:], ESPECIES + ["Consenso"],
                  r"\textbf{Matrices de transición a un paso $\hat P$} (1 paso $=0{,}1$ Ma), por especie de calibración, y matriz consenso",
                  lambda v: v.replace(".", ","))),
    ]
    cells[0] = re.sub(r"\A# .*\n", "", cells[0])  # el título va en enunciado.tex
    refs = cells.pop()  # referencias: lista con sangría francesa
    body = "\\setlist{itemsep=2pt,topsep=2pt,parsep=2pt}\n\\setstretch{1.1}% interlineado del cuerpo; la plantilla usa onehalfspacing (= 1.241 a 12pt). Quitar esta línea para volver al de la plantilla\n\n" + "\n\n".join(convert(c) for c in cells)
    paras = [p.strip() for p in refs.split("\n\n")[1:] if p.strip()]
    body += "\n\n\\section*{Referencias}\n{\\footnotesize\\setstretch{1}\\begin{list}{}{\\leftmargin=1.2cm\\itemindent=-1.2cm\\itemsep=1pt\\parsep=0pt}\n" + \
        "\n".join(r"\item " + inline(p) for p in paras) + "\n\\end{list}}\n"
    open(sys.argv[2], "w", encoding="utf-8").write(body)
