#!/usr/bin/env python3
"""Génère index.html et une page par app (<id>/index.html) à partir de apps.json.

Pour modifier le site : éditer apps.json (ou assets/site.css), puis lancer
    python3 build.py
et pousser les fichiers produits. Aucune dépendance en dehors de Python 3.
"""
import json, re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
APPS = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
SITE = "https://blckdvc.github.io"
TITLE = "blckdvc — little apps, big shortcuts"
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='14' fill='%23111214'/%3E%3Ctext x='32' y='45' "
           "font-family='-apple-system,Helvetica,Arial' font-weight='700' font-size='38' "
           "text-anchor='middle' fill='%23fff'%3Eb%3C/text%3E%3C/svg%3E")

def strip(s): return re.sub(r"<[^>]+>", "", s)

def icon(a, p, size):
    if a.get("icon"):
        return f'<img src="{p}{a["icon"]}" alt="" width="{size}" height="{size}">'
    return f'<div class="glyph" aria-hidden="true">{a["name"][0]}</div>'

def head(title, desc, image, p, url):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{SITE}/{image}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#eef0f3">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{p}assets/site.css">
</head>"""

def side(p, current):
    def item(a):
        cur = ' aria-current="page"' if current is a else ""
        return f'<a class="item" href="{p}{a["id"]}/"{cur}>{icon(a, p, 28)}<span>{a["name"]}</span></a>'
    groups = []
    for g in dict.fromkeys(a["group"] for a in APPS):
        groups.append(f'<h2>{g}</h2>' + "".join(item(a) for a in APPS if a["group"] == g))
    cur = ' aria-current="page"' if current is None else ""
    return f"""<nav class="side" aria-label="Apps">
    <a class="logo" href="{p or './'}"><i aria-hidden="true"></i>blckdvc</a>
    <a class="item" href="{p or './'}"{cur}><span class="home" aria-hidden="true">⌂</span><span>Overview</span></a>
    {''.join(groups)}
    <div class="foot"><a href="#support">Support the work</a><a href="https://github.com/blckdvc">GitHub ↗</a></div>
  </nav>"""

def shell(p, current, body):
    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="layout">
  {side(p, current)}
  <main id="main"><div class="panel">
    <div class="content">
{body}
    </div>
{footer(p)}
  </div></main>
</div>
<script>
  // Sur mobile, la bande d'icônes montre l'app ouverte.
  const here = document.querySelector(".side [aria-current]");
  if (here && matchMedia("(max-width: 760px)").matches) {{
    const side = here.parentElement;
    side.scrollLeft = here.offsetLeft - (side.clientWidth - here.offsetWidth) / 2;
  }}
</script>"""

def footer(p):
    return f"""    <footer id="support">
      <div>
        <h2>Free, and staying that way.</h2>
        <p>If one of these saves you an afternoon and you feel like it, buy me a few tokens. They go straight back into the next tool.</p>
        <a class="tokens" href="https://paypal.me/lbenh"><img src="{p}assets/buy-me-tokens.png" alt="Buy me tokens" width="179" height="40"></a>
      </div>
      <div>
        <p><b>Source and issues.</b> Everything lives on <a href="https://github.com/blckdvc">github.com/blckdvc</a>. Bug reports are welcome there.</p>
        <p class="small">NASLab, Report Workshop and the Homebridge plugins are independent projects; Nessus, Tenable, Diagral, Somfy, TaHoma and Cozytouch are trademarks of their owners.<br>© 2026 blckdvc</p>
      </div>
    </footer>"""

FIRST_LAUNCH = '<p class="note"><b>First launch.</b> The Mac apps are not notarized by Apple. macOS refuses to open them the first time: right-click the app, choose Open, then confirm.</p>'

VERSION_JS = """<script>
  // Affiche la dernière version publiée ; le texte de la page sert de repli.
  document.querySelectorAll("[data-repo], [data-npm]").forEach(async (el) => {
    try {
      const npm = el.dataset.npm;
      const r = await fetch(npm
        ? `https://registry.npmjs.org/${npm.replace("/", "%2F")}/latest`
        : `https://api.github.com/repos/blckdvc/${el.dataset.repo}/releases/latest`);
      if (!r.ok) return;
      const d = await r.json();
      const tag = npm ? d.version && "v" + d.version : d.tag_name;
      if (tag) el.textContent = el.textContent.replace(/^\\S+/, tag);
    } catch (_) {}
  });
</script>"""

def ver(a):
    repo = (f' data-npm="{a["npm"]}"' if a.get("npm")
            else f' data-repo="{a["repo"]}"' if a.get("repo") else "")
    return f'<span class="ver"{repo}>{a["version"]}</span>'

# Mosaïque de l'accueil : grille de 6 colonnes. Chaque groupe porte un titre ;
# les tailles sont choisies pour que chaque rangée soit pleine.
SPANS = {1: [6], 2: [3, 3], 3: [2, 2, 2], 4: [3, 3, 3, 3], 5: [3, 3, 2, 2, 2], 6: [2] * 6}

def exposes(a, cls):
    """Plugins have no window to capture: a card lists what appears in Apple Home."""
    rows = "".join(f"<li>{x}</li>" for x in a["exposes"])
    return f'<div class="{cls}" aria-hidden="true"><span>In Apple Home</span><ul>{rows}</ul></div>'

def home():
    def tile(a, span):
        if a.get("screenshot"):
            pic = f'<img class="pic{" flat" if a.get("flat") else ""}" src="{a["screenshot"]}" alt="" width="1600" loading="lazy">'
        else:
            pic = exposes(a, "pic card")
        return f'''          <a class="tile s{span}" href="{a['id']}/" style="--a:{a['accent']}">
            <div class="t">{icon(a, '', 44)}<div><h3>{a['name']}</h3><span class="s">{a['short']}</span></div></div>
            <p>{a['hook']}</p>
            {pic}
          </a>'''
    names = list(dict.fromkeys(a["group"] for a in APPS))
    blocks = []
    # Les petits groupes (une ou deux apps) partagent une rangée.
    i = 0
    while i < len(names):
        g = names[i]; members = [a for a in APPS if a["group"] == g]
        nxt = [a for a in APPS if i + 1 < len(names) and a["group"] == names[i + 1]]
        if len(members) + len(nxt) == 3 and nxt:
            row = [(g, members), (names[i + 1], nxt)]; i += 2
        else:
            row = [(g, members)]; i += 1
        total = sum(len(m) for _, m in row)
        spans = iter(SPANS.get(total, [2] * total))
        parts = []
        for name, ms in row:
            ss = [next(spans) for _ in ms]
            parts.append(f'''        <section class="group" style="grid-column: span {sum(ss) if len(row) > 1 else 6}">
          <h2>{name}</h2>
          <div class="mosaic" style="grid-template-columns: repeat({sum(ss) if len(row) > 1 else 6}, 1fr)">
{chr(10).join(tile(a, sp) for a, sp in zip(ms, ss))}
          </div>
        </section>''')
        blocks.append('      <div class="row">\n' + "\n".join(parts) + '\n      </div>')
    groups = "\n".join(blocks)
    n = len(APPS)
    words = {7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven"}.get(n, str(n))
    desc = f"{words} free, open-source tools and Homebridge plugins by blckdvc, each built to do one thing well."
    body = f"""      <section class="intro">
        <h1>Little apps. Big shortcuts.</h1>
        <p>{words} tools I wrote because the one I wanted didn't exist. Each one is free, open-source, and small enough to read in an evening.</p>
        <ul class="chips"><li>Free and open-source</li><li>Native, no Electron</li><li>English and French</li><li>They update themselves</li></ul>
      </section>
{groups}"""
    return f"""{head(TITLE, desc, 'assets/fouine.png', '', SITE + '/')}
<body>
{shell('', None, body)}
<script>
  // Les anciens liens (blckdvc.github.io/#audiolook) mènent à la page de l'app.
  const old = location.hash.slice(1);
  if ({json.dumps([a["id"] for a in APPS])}.includes(old)) location.replace(old + "/");
</script>
</body>
</html>
"""

def page(a):
    p = "../"
    btns = "".join(f'<a class="btn{" primary" if b["primary"] else ""}" href="{b["href"]}">{b["label"]}</a>' for b in a["buttons"])
    feats = "\n".join(f"          <li>{f}</li>" for f in a["features"])
    flat = ' class="flat"' if a.get("flat") else ""
    note = FIRST_LAUNCH if a.get("mac") else ""
    if a.get("screenshot"):
        visual = f'''<a class="shot" href="{p}{a['screenshot']}"><img{flat} src="{p}{a['screenshot']}" width="1600" alt="{escape(a['alt'])}"></a>'''
    else:
        visual = f'''<div class="shot install">
          <h2>Install</h2>
          <p>In the Homebridge UI, open <b>Plugins</b> and search for <code>{a['npm']}</code>, or run:</p>
          <pre><code>npm install -g {a['npm']}</code></pre>
          {exposes(a, "card")}
          <p class="req">{a['requires']}</p>
        </div>'''
    body = f"""      <header class="apphead">
        {icon(a, p, 104)}
        <div>
          <h1>{a['name']}</h1>
          <div class="kind">{a['kind']}</div>
          <div class="btns">{btns}{ver(a)}</div>
        </div>
      </header>
      <div class="cols">
        {visual}
        <div>
          <p class="hook">{a['hook']}</p>
          <p class="lead">{a['lead']}</p>
          <ul class="features">
{feats}
          </ul>
          {note}
        </div>
      </div>"""
    return f"""{head(f"{a['name']} — {strip(a['kind'])} · blckdvc", strip(a['hook']) + ' ' + strip(a['lead']), a['screenshot'] or a['icon'], p, f"{SITE}/{a['id']}/")}
<body style="--a:{a['accent']}">
{shell(p, a, body)}
{VERSION_JS}
</body>
</html>
"""

(ROOT / "index.html").write_text(home(), encoding="utf-8")
for a in APPS:
    d = ROOT / a["id"]; d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page(a), encoding="utf-8")
print(f"index.html + {len(APPS)} app pages written")
