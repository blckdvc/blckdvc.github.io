# blckdvc.github.io

The page that presents my tools: <https://blckdvc.github.io>

Plain static HTML, served by GitHub Pages: a home page (`index.html`) and one page per app (`<app>/index.html`), sharing `assets/site.css`. Images live in `assets/`.

The pages are generated from `apps.json`. To change a text, a version or add an app, edit `apps.json` (or `assets/site.css` for the look), then run:

```sh
python3 build.py
```

and push the result. Python 3 is the only requirement. To preview, run `python3 -m http.server` and open <http://localhost:8000>.
