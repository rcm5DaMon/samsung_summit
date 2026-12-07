"""Build the site: one page per target from dashboard.html, index.html (= Summit Device) and the data files.

    python scripts/build_pages.py _site

writes _site/summit.html, aseries.html, racing.html, pesta.html (dashboard.html with its page set),
_site/index.html (= the HOME dashboard, so the main link opens it straight away) and _site/data/<page>.json.
Used by the deploy job in .github/workflows/refresh.yml.
"""
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ("summit", "aseries", "racing", "pesta")
# Dashboards that are published and shown as tabs. The others are not built (their data is still refreshed),
# so to bring one back just add it here, e.g. ACTIVE = ("summit", "aseries", "racing", "pesta").
ACTIVE = ("summit", "aseries", "pesta")
HOME = "pesta"             # the dashboard the main link (…/samsung_summit/) opens; must be in ACTIVE

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
(out / "data").mkdir(parents=True, exist_ok=True)
tpl = (ROOT / "dashboard.html").read_text(encoding="utf-8")
assert '"__PAGE__"' in tpl, "dashboard.html must contain the __PAGE__ placeholder"
assert HOME in ACTIVE and all(p in PAGES for p in ACTIVE), "HOME must be one of ACTIVE, and ACTIVE only known pages"
nav = ",".join(f'"{p}"' for p in ACTIVE)
for page in ACTIVE:
    html = tpl.replace('"__PAGE__"', f'"{page}"').replace('["__ACTIVE__"]', f"[{nav}]")
    (out / f"{page}.html").write_text(html, encoding="utf-8")
    shutil.copy(ROOT / "data" / f"{page}.json", out / "data" / f"{page}.json")
shutil.copy(out / f"{HOME}.html", out / "index.html")
print(f"Built {len(ACTIVE)} dashboard page(s) {ACTIVE} into {out} (index.html = {HOME})")
