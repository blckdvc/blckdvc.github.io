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
TITLE = "blckdvc — small native tools for the Mac"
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
<meta name="theme-color" content="#fbfbfa">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{p}assets/site.css">
</head>"""

def bar(p, home):
    cur = ' aria-current="page"' if home else ""
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="bar">
  <div class="wrap">
    <a class="logo" href="{p or './'}"><i aria-hidden="true"></i>blckdvc</a>
    <nav aria-label="Main">
      <a href="{p or './'}"{cur}>Apps</a>
      <a class="opt" href="#support">Support</a>
      <a href="https://github.com/blckdvc">GitHub ↗</a>
    </nav>
  </div>
</header>"""

def footer(p):
    return f"""<footer id="support">
  <div class="wrap">
    <div>
      <h2>Free, and staying that way.</h2>
      <p>If one of these saves you an afternoon and you feel like it, buy me a few tokens. They go straight back into the next tool.</p>
      <a class="tokens" href="https://paypal.me/lbenh"><img src="{p}assets/buy-me-tokens.png" alt="Buy me tokens" width="179" height="40"></a>
    </div>
    <div>
      <p><b>First launch.</b> The Mac apps are not notarized by Apple. macOS refuses to open them the first time: right-click the app, choose Open, then confirm.</p>
      <p><b>Source and issues.</b> Everything lives on <a href="https://github.com/blckdvc">github.com/blckdvc</a>. Bug reports are welcome there.</p>
      <p class="small">NASLab and Report Workshop are independent projects; Nessus and Tenable are trademarks of their owner.<br>© 2026 blckdvc</p>
    </div>
  </div>
</footer>"""

VERSION_JS = """<script>
  // Affiche la dernière version publiée ; le texte de la page sert de repli.
  document.querySelectorAll("[data-repo]").forEach(async (el) => {
    try {
      const r = await fetch(`https://api.github.com/repos/blckdvc/${el.dataset.repo}/releases/latest`);
      if (!r.ok) return;
      const tag = (await r.json()).tag_name;
      if (tag) el.textContent = el.textContent.replace(/^\\S+/, tag);
    } catch (_) {}
  });
</script>"""

def ver(a):
    repo = f' data-repo="{a["repo"]}"' if a.get("repo") else ""
    return f'<span class="ver"{repo}>{a["version"]}</span>'

def home():
    cards = "\n".join(f"""    <a class="card" href="{a['id']}/" style="--a:{a['accent']}">
      <div class="top">{icon(a, '', 48)}<div><h2>{a['name']}</h2><small>{a['short']}</small></div></div>
      <p>{a['hook']}</p>
      <div class="thumb"><img{' class="flat"' if a.get('flat') else ''} src="{a['screenshot']}" alt="" loading="lazy" width="1600"></div>
    </a>""" for a in APPS)
    n = len(APPS)
    words = {7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}.get(n, str(n))
    desc = f"{words} free, open-source tools by blckdvc, each built to do one thing well."
    return f"""{head(TITLE, desc, 'assets/fouine.png', '', SITE + '/')}
<body class="home">
{bar('', True)}
<main id="main">
  <section class="hero wrap">
    <h1>Small tools, <span>built to do one thing well.</span></h1>
    <p>{words} utilities I wrote because the one I wanted didn't exist. Each one is free, open-source, and small enough to read in an evening.</p>
    <ul class="chips">
      <li>Free and open-source</li>
      <li>Native, no Electron</li>
      <li>English and French</li>
      <li>They update themselves</li>
    </ul>
  </section>
  <div class="grid wrap">
{cards}
  </div>
</main>
{footer('')}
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
    feats = "\n".join(f"      <li>{re.sub(r'^(<b>.*?</b>)[:,]?\s*', r'\1', f)}</li>" for f in a["features"])
    others = "".join(f'<a href="../{o["id"]}/">{icon(o, p, 28)}{o["name"]}</a>' for o in APPS if o is not a)
    flat = ' class="flat"' if a.get("flat") else ""
    return f"""{head(f"{a['name']} — {strip(a['kind'])} · blckdvc", strip(a['hook']) + ' ' + strip(a['lead']), a['screenshot'], p, f"{SITE}/{a['id']}/")}
<body style="--a:{a['accent']}">
{bar(p, False)}
<main id="main" class="wrap">
  <nav class="crumb" aria-label="Breadcrumb"><a href="../">Apps</a> › <b>{a['name']}</b></nav>
  <section class="apphero">
    <div>
      <div class="id">{icon(a, p, 88)}<div><h1>{a['name']}</h1><div class="kind">{a['kind']}</div></div></div>
      <p class="hook">{a['hook']}</p>
    </div>
    <div class="dl"><div class="row">{btns}</div>{ver(a)}</div>
  </section>
  <div class="stage"><a href="{p}{a['screenshot']}"><img{flat} src="{p}{a['screenshot']}" width="1600" alt="{escape(a['alt'])}"></a></div>
  <p class="lead">{a['lead']}</p>
  <ul class="features">
{feats}
  </ul>
  <section class="others"><h2>More tools</h2><div>{others}</div></section>
</main>
{footer(p)}
{VERSION_JS}
</body>
</html>
"""

(ROOT / "index.html").write_text(home(), encoding="utf-8")
for a in APPS:
    d = ROOT / a["id"]; d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page(a), encoding="utf-8")
print(f"index.html + {len(APPS)} app pages written")
