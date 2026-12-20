"""Build the styled document pages in docs/ from the Markdown sources.

The Markdown files stay the source of truth (they also read well on GitHub).
This script renders each one into a page that matches the prototype's look:
same type, colors and color key, a document header, a sidebar of all
documents, and an "on this page" outline.

    pip install markdown
    python docs/build_docs.py
"""
import html
import os
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"

# slug, source, group, kind, short nav label, one-line summary for the hub
DOCS = [
    ("interview-notes", "2_product/interview_notes.md", "Discovery", "Research notes", "Interview notes",
     "Five conversations with people who handle hardware failures, the synthesis, and what changed in the PRD."),
    ("interview-guide", "2_product/interview_guide.md", "Discovery", "Interview guide", "Interview guide",
     "The questions I asked, a notes template, and how I synthesized the answers."),
    ("prd", "2_product/prd.md", "Product", "Product requirements", "PRD",
     "Problem, users, requirements with acceptance criteria, success metrics, rollout and risks."),
    ("competitive-scan", "2_product/competitive_scan.md", "Product", "Market research", "Competitive scan",
     "How Tulip, Siemens Opcenter, Arena and spreadsheets handle containment, and where the gap is."),
    ("prototype", "4_containment_prototype/README.md", "Build", "How it works", "Prototype",
     "How the working prototype is laid out and what each part computes."),
    ("data-model", "1_build_traceability/README.md", "Build", "Data model", "Data model",
     "The traceability model behind the prototype: parts, batches, serials, install history, tests and NCRs."),
    ("dashboards", "3_quality_dashboard/README.md", "Build", "Metrics", "Dashboards",
     "The quality dashboard and the usage funnel I'd use to measure the launch."),
]
SRC_TO_SLUG = {src: slug for slug, src, *_ in DOCS}

CSS = r"""
:root{--red:#d92d20;--orange:#f08c00;--green:#12a05c;--gray:#c4c4bf;color-scheme:light;--bg:#f6f6f4;--surface:#fff;--surface-2:#fafaf9;--text:#191919;--muted:#626262;--border:#e4e4e1;
--accent:#1f6fd1;--accent-bg:#eaf2fd;--warn:#a6450a;--warn-bg:#fff4e5;--crit:#b42318;--crit-bg:#fef3f2;--ok:#027a48;--ok-bg:#ecfdf3}
@media (prefers-color-scheme:dark){:root{--red:#f97066;--orange:#f5a35c;--green:#4ed39a;--gray:#5c5c5c;color-scheme:dark;--bg:#121212;--surface:#1c1c1c;--surface-2:#222;--text:#efefef;--muted:#a3a3a3;--border:#323232;
--accent:#4d9af0;--accent-bg:#16273d;--warn:#f5a35c;--warn-bg:#3a2612;--crit:#f97066;--crit-bg:#3b1715;--ok:#4ed39a;--ok-bg:#10301f}}
*{box-sizing:border-box}html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent);text-underline-offset:3px;text-decoration-color:color-mix(in srgb,var(--accent) 40%,transparent)}
.topbar{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:20px;padding:12px 28px;background:var(--surface);border-bottom:1px solid var(--border)}
.brand{font-weight:700;font-size:16px;color:var(--text);text-decoration:none}.brand span{color:var(--muted);font-weight:400;margin-left:8px;font-size:14px}
.grow{flex:1}.topbar nav{display:flex;gap:18px;font-size:14px}.topbar nav a{text-decoration:none;color:var(--muted)}.topbar nav a.on,.topbar nav a:hover{color:var(--text)}
.shell{display:grid;grid-template-columns:230px minmax(0,1fr) 210px;gap:36px;max-width:1320px;margin:0 auto;padding:28px 28px 80px}
.shell.wide{grid-template-columns:230px minmax(0,1fr)}.shell.wide .toc{display:none}
@media (max-width:1100px){.shell{grid-template-columns:210px minmax(0,1fr)}.toc{display:none}}
@media (max-width:760px){.shell{grid-template-columns:1fr}.side{display:none}}
.side,.toc{position:sticky;top:76px;align-self:start;font-size:14px}
.side h4,.toc h4{font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:18px 0 6px}.side h4:first-child,.toc h4:first-child{margin-top:4px}
.side a{display:block;padding:6px 10px;border-radius:8px;color:var(--text);text-decoration:none;margin:1px 0}.side a:hover{background:var(--surface)}
.side a.on{background:var(--accent-bg);color:var(--accent);font-weight:600}
.toc a{display:block;color:var(--muted);text-decoration:none;padding:3px 0 3px 12px;border-left:2px solid var(--border);line-height:1.4}.toc a:hover{color:var(--text);border-left-color:var(--accent)}
.doc{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:40px 52px 48px;min-width:0}
@media (max-width:760px){.doc{padding:24px 20px}}
.eyebrow{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.doc h1{font-size:34px;line-height:1.15;margin:6px 0 12px;letter-spacing:-.01em}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}.chip{font-size:12.5px;color:var(--muted);background:var(--surface-2);border:1px solid var(--border);border-radius:99px;padding:2px 10px}
.dochead{border-bottom:1px solid var(--border);padding-bottom:22px;margin-bottom:8px}
.hnote{font-size:14px;color:var(--muted);margin:10px 0 0}
.lede{font-size:18px;color:var(--muted);margin:12px 0 0}
.doc h2{font-size:22px;margin:40px 0 12px;padding-top:20px;border-top:1px solid var(--border);letter-spacing:-.005em}
.dochead+h2,.dochead+*+h2{border-top:0;padding-top:0}
.doc h3{font-size:17px;margin:26px 0 8px}
.doc p,.doc li{max-width:72ch}.doc ul,.doc ol{padding-left:22px}.doc li{margin:5px 0}.doc li::marker{color:var(--muted)}
.doc strong{font-weight:650}
.doc code{font:13.5px ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--surface-2);border:1px solid var(--border);border-radius:5px;padding:1px 5px}
.doc pre{background:var(--surface-2);border:1px solid var(--border);border-radius:10px;padding:14px 16px;overflow-x:auto}.doc pre code{border:0;padding:0;background:none}
.doc img{max-width:100%;border:1px solid var(--border);border-radius:12px}
.doc blockquote{margin:16px 0;padding:12px 16px;border-left:5px solid var(--accent);background:var(--accent-bg);border-radius:0 10px 10px 0}.doc blockquote p{margin:4px 0}
.callout{margin:16px 0;padding:12px 16px;border-left:5px solid var(--orange);background:var(--warn-bg);border-radius:0 10px 10px 0;font-size:15px}
.tw{overflow-x:auto;margin:16px 0;border:1px solid var(--border);border-radius:12px}
.doc table{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.5}
.doc th{text-align:left;font-weight:600;font-size:12.5px;color:var(--muted);background:var(--surface-2);padding:10px 12px;border-bottom:1px solid var(--border);white-space:nowrap}
.doc td{padding:10px 12px;border-bottom:1px solid var(--border);vertical-align:top}.doc tr:last-child td{border-bottom:0}
.doc td:first-child{font-weight:600}
table.kv td:first-child{width:170px;color:var(--muted);font-weight:500}table.kv thead{display:none}
.label{display:flex;align-items:center;gap:8px;margin:24px 0 6px;font-weight:700;font-size:15px}.label .t{font-size:12px;font-weight:600;color:var(--muted);background:var(--surface-2);border:1px solid var(--border);border-radius:99px;padding:1px 8px}
.person{border:1px solid var(--border);border-radius:12px;padding:4px 20px 8px;margin:14px 0;background:var(--surface-2)}
.person h3{display:flex;align-items:center;gap:10px}.person h3 .n{display:inline-flex;width:26px;height:26px;border-radius:50%;background:var(--accent);color:#fff;font-size:13px;align-items:center;justify-content:center;flex:none}
.meter{display:flex;align-items:center;gap:8px;white-space:nowrap;font-weight:600}.meter .dots{display:inline-flex;gap:3px}.meter .dots i{width:9px;height:9px;border-radius:50%;background:var(--gray)}.meter .dots i.on{background:var(--accent)}
.pri{display:inline-block;font-size:12px;font-weight:700;border-radius:99px;padding:1px 9px}.pri.p0{background:var(--crit-bg);color:var(--crit)}.pri.p1{background:var(--warn-bg);color:var(--warn)}.pri.p2{background:var(--surface-2);color:var(--muted);border:1px solid var(--border)}
.yn{display:inline-flex;gap:7px;align-items:baseline}.yn::before{content:"";flex:none;width:9px;height:9px;border-radius:50%;background:var(--c);transform:translateY(-1px)}
.key{display:flex;gap:16px;flex-wrap:wrap;font-size:12.5px;color:var(--muted);margin:8px 0 0}.key span{display:inline-flex;align-items:center;gap:6px}.key span::before{content:"";width:9px;height:9px;border-radius:50%;background:var(--c)}
.pager{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:44px;padding-top:20px;border-top:1px solid var(--border)}
.pager a{display:block;border:1px solid var(--border);border-radius:12px;padding:12px 16px;text-decoration:none;color:var(--text)}.pager a:hover{border-color:var(--accent)}
.pager .k{font-size:12px;color:var(--muted)}.pager .v{font-weight:600}.pager .next{text-align:right;grid-column:2}
.hub{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:10px 0 0}
.hub a{display:block;border:1px solid var(--border);border-radius:14px;padding:16px 18px;text-decoration:none;color:var(--text);background:var(--surface-2)}.hub a:hover{border-color:var(--accent)}
.hub .k{font-size:11.5px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--accent)}.hub .v{font-weight:700;font-size:17px;margin:3px 0}.hub p{margin:0;color:var(--muted);font-size:14.5px}
footer{color:var(--muted);font-size:13px;margin-top:28px}
@media print{.topbar,.side,.toc,.pager{display:none}.shell{display:block;padding:0}.doc{border:0;padding:0}body{background:#fff}}
"""


def rel(target: Path) -> str:
    return os.path.relpath(target, OUT).replace(os.sep, "/")


def fix_links(body: str, src: str) -> str:
    base = (ROOT / src).parent

    def sub(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#)", url):
            return m.group(0)
        path, _, frag = url.partition("#")
        target = (base / path).resolve()
        key = target.relative_to(ROOT).as_posix() if target.is_relative_to(ROOT) else None
        if key in SRC_TO_SLUG:
            new = SRC_TO_SLUG[key] + ".html"
        else:
            new = rel(target)
        return f'{attr}="{new}{"#" + frag if frag else ""}"'
    body = re.sub(r'(href|src)="([^"]+)"', sub, body)
    labels = {Path(src_).name: lab for _, src_, _, _, lab, _ in DOCS if not src_.endswith("README.md")}
    return re.sub(r">(?:<code>)?([a-z_]+\.md)(?:</code>)?<", lambda m: f">{labels.get(m.group(1), m.group(1))}<", body)


def enhance(body: str, slug: str) -> str:
    body = re.sub(r"<table>", '<div class="tw"><table>', body)
    body = body.replace("</table>", "</table></div>")
    # A two-column table with an empty header is a key/value table.
    body = re.sub(r'<div class="tw"><table>\s*<thead>\s*<tr>\s*<th></th>\s*<th></th>',
                  '<div class="tw"><table class="kv"><thead><tr><th></th><th></th>', body)
    # A paragraph that is only bold text is a section label; "(3 min)" becomes a tag.
    def label(m):
        text = m.group(1)
        t = re.search(r"\s*\((\d+ min)\)", text)
        tag = f'<span class="t">{t.group(1)}</span>' if t else ""
        text = (text[:t.start()] + text[t.end():]) if t else text
        return f'<div class="label">{text}{tag}</div>'
    body = re.sub(r"<p><strong>([^<]+)</strong></p>", label, body)
    # Counts like "5 of 5" become a dot meter.
    def meter(m):
        k, n = int(m.group(1)), int(m.group(2))
        dots = "".join(f'<i class="{"on" if i < k else ""}"></i>' for i in range(n))
        return f'<td><span class="meter"><span class="dots" aria-hidden="true">{dots}</span>{k} of {n}</span>{m.group(3)}</td>'
    body = re.sub(r"<td>(\d) of (\d)\b([^<]*)</td>", meter, body)
    # Requirement priorities become pills.
    body = re.sub(r"<td>(P[0-2])</td>", lambda m: f'<td><span class="pri {m.group(1).lower()}">{m.group(1)}</span></td>', body)
    if slug == "competitive-scan":
        # Same color key as the prototype: green yes, red no, gray unknown.
        def yn(m):
            text = m.group(1)
            plain = re.sub(r"<[^>]+>", "", text).strip().lower()
            c = "gray" if plain.startswith("not stated") else "green" if plain.startswith(("yes", "possible")) else "red" if plain.startswith(("no", "someone searches")) else None
            return f'<td><span class="yn" style="--c:var(--{c})">{text}</span></td>' if c else m.group(0)
        body = re.sub(r"<td>(.*?)</td>", yn, body)
        body = body.replace("</table></div>", '</table></div><div class="key"><span style="--c:var(--green)">Yes</span><span style="--c:var(--red)">No</span><span style="--c:var(--gray)">Not stated publicly</span></div>', 1)
    if slug == "interview-notes":
        # Each person's section becomes a card with a numbered badge.
        parts = re.split(r'(<h3 id="[^"]+">\d\. .*?</h3>)', body)
        out = [parts[0]]
        for i in range(1, len(parts), 2):
            h3, rest = parts[i], parts[i + 1]
            end = rest.find("<h2")
            section, after = (rest, "") if end < 0 else (rest[:end], rest[end:])
            h3 = re.sub(r'(<h3 id="[^"]+">)(\d)\. ', r'\1<span class="n">\2</span>', h3)
            out.append(f'<section class="person">{h3}{section}</section>{after}')
        body = "".join(out)
    return body


def page(title, slug, inner, toc=""):
    groups = {}
    for d in DOCS:
        groups.setdefault(d[2], []).append(d)
    side = "".join(f"<h4>{g}</h4>" + "".join(f'<a href="{d[0]}.html" class="{"on" if d[0] == slug else ""}">{d[4]}</a>' for d in ds) for g, ds in groups.items())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Failure containment</title><style>{CSS}</style></head><body>
<header class="topbar"><a class="brand" href="../index.html">Failure containment<span>A product case study</span></a><span class="grow"></span>
<nav><a href="../index.html">Overview</a><a href="index.html" class="{"on" if slug != "prototype-app" else ""}">Documents</a><a href="../4_containment_prototype/containment_app.html">Prototype</a></nav></header>
<div class="shell"><nav class="side" aria-label="Documents"><h4><a href="index.html" style="padding:0;display:inline;color:inherit">All documents</a></h4>{side}</nav>
<main class="doc">{inner}</main>{toc}</div></body></html>""".replace('<div class="shell">', '<div class="shell wide">' if 'class="toc"></aside>' in toc else '<div class="shell">')


def build():
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists", "fenced_code"])
    for i, (slug, src, group, kind, label, summary) in enumerate(DOCS):
        text = (ROOT / src).read_text()
        title = re.match(r"#\s+(.+)", text).group(1).strip()
        text = re.sub(r"^#\s+.+\n", "", text, count=1)
        # An italic first line ("*Author · Date · Status*") becomes metadata chips.
        chips = []
        m = re.match(r"\s*\*([^*\n]+)\*\s*\n", text)
        if m:
            chips = [c.strip() for c in m.group(1).split("·") if c.strip()]
            text = text[m.end():]
        md.reset()
        body = md.convert(text)
        toc = [(t["id"], t["name"]) for t in md.toc_tokens]
        body = enhance(fix_links(body, src), slug)
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        note = " ".join(c for c in chips if len(c) > 45)
        chips = [c for c in chips if len(c) <= 45] + [f"{max(1, round(words / 230))} min read"]
        head = f"""<div class="dochead"><div class="eyebrow">{group} · {kind}</div><h1>{html.escape(title)}</h1>
          <div class="chips">{"".join(f'<span class="chip">{html.escape(c)}</span>' for c in chips)}</div>{f'<p class="hnote">{html.escape(note)}</p>' if note else ""}</div>"""
        prev = DOCS[i - 1] if i > 0 else None
        nxt = DOCS[i + 1] if i + 1 < len(DOCS) else None
        pager = '<div class="pager">' + (f'<a href="{prev[0]}.html"><div class="k">← Previous</div><div class="v">{prev[4]}</div></a>' if prev else "") + \
            (f'<a class="next" href="{nxt[0]}.html"><div class="k">Next →</div><div class="v">{nxt[4]}</div></a>' if nxt else "") + "</div>"
        toc_html = f'<aside class="toc"><h4>On this page</h4>{"".join(f"<a href=\"#{a}\">{html.escape(n)}</a>" for a, n in toc)}</aside>' if len(toc) > 1 else "<aside class=\"toc\"></aside>"
        (OUT / f"{slug}.html").write_text(page(title, slug, head + body + pager, toc_html))
    cards = "".join(f'<a href="{d[0]}.html"><div class="k">{d[2]} · {d[3]}</div><div class="v">{d[4]}</div><p>{d[5]}</p></a>' for d in DOCS)
    hub = f"""<div class="dochead"><div class="eyebrow">Failure containment · Product case study</div><h1>Documents</h1>
      <p class="lede">Everything behind the prototype, in the order I'd read it: what I heard in discovery, what I decided to build and why, and how it works.</p></div>
      <div class="hub">{cards}</div><footer>All build, test and usage data in these documents is synthetic. Interview quotes are paraphrased from my notes.</footer>"""
    (OUT / "index.html").write_text(page("Documents", "index", hub, '<aside class="toc"></aside>'))
    print(f"Wrote {len(DOCS) + 1} pages to {OUT}")


if __name__ == "__main__":
    build()
