#!/usr/bin/env python3
"""Apply the ColorHunt palette to the original Mishkat application source."""
import base64
import gzip
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = [ROOT / "payload" / f"part-{i}.txt" for i in range(1, 7)]

def replace_once(source, old, new, label):
    if old in source:
        return source.replace(old, new, 1)
    if new in source:
        return source
    raise RuntimeError(f"Could not find expected source block for: {label}")

encoded = "".join(p.read_text(encoding="ascii").strip() for p in PARTS)
app = gzip.decompress(base64.b64decode(encoded, validate=True)).decode("utf-8")

app = replace_once(app, """                        parchment: '#F8F6F0',
                        emeraldDeep: '#0F4C3A',
                        emeraldDark: '#14532D',
                        emeraldLight: '#166B52',
                        antiqueGold: '#B48A3E',
                        goldLight: '#DFC388',
                        darkBg: '#0F1714',
                        darkCard: '#17221E',
                        darkBorder: '#24362F'""", """                        parchment: '#F1F5F7',
                        emeraldDeep: '#0B132B',
                        emeraldDark: '#1C2541',
                        emeraldLight: '#3A506B',
                        antiqueGold: '#5BC0BE',
                        goldLight: '#5BC0BE',
                        darkBg: '#0B132B',
                        darkCard: '#1C2541',
                        darkBorder: '#3A506B'""", "Tailwind palette")

css_start = "        /* زخرفة هندسية إسلامية هادئة للترويسة */"
css_end = "    </style>"
new_css = """        /* ColorHunt palette */
        .islamic-header {
            background-color: #0B132B;
            background-image: radial-gradient(rgba(91, 192, 190, 0.11) 1px, transparent 1px),
                              radial-gradient(rgba(58, 80, 107, 0.16) 1px, #0B132B 1px);
            background-size: 28px 28px;
            background-position: 0 0, 14px 14px;
        }
        .dark .islamic-header {
            background-color: #0B132B;
            background-image: radial-gradient(rgba(91, 192, 190, 0.10) 1px, transparent 1px),
                              radial-gradient(rgba(58, 80, 107, 0.15) 1px, #0B132B 1px);
        }
        mark.search-highlight {
            background-color: rgba(91, 192, 190, 0.25);
            color: inherit;
            padding: 0 3px;
            border-radius: 4px;
            border-bottom: 2px solid #5BC0BE;
        }
        .dark mark.search-highlight { background-color: rgba(91, 192, 190, 0.22); color: #D8F5F3; }
        ::-webkit-scrollbar { width: 7px; height: 7px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #3A506B; border-radius: 9999px; }
        input[type="checkbox"], input[type="radio"] { accent-color: #5BC0BE; }
        .dark input[type="checkbox"], .dark input[type="radio"] { accent-color: #5BC0BE; }
"""
if css_start in app:
    start = app.index(css_start)
    app = app[:start] + new_css + app[app.index(css_end, start):]
elif "ColorHunt palette" not in app:
    raise RuntimeError("Original CSS block not found")

old_grade = """                return 'bg-emerald-100 text-emerald-900 dark:bg-emerald-900/40 dark:text-emerald-200 border-emerald-300 dark:border-emerald-700';
            }
            return 'bg-amber-100 text-amber-900 dark:bg-amber-900/30 dark:text-amber-200 border-amber-300 dark:border-amber-700';"""
new_grade = """                return 'bg-emeraldDeep/10 text-emeraldDeep dark:bg-antiqueGold/15 dark:text-goldLight border-emeraldLight/30 dark:border-darkBorder';
            }
            return 'bg-parchment text-gray-700 dark:bg-darkBg dark:text-gray-200 border-gray-300 dark:border-darkBorder';"""
app = replace_once(app, old_grade, new_grade, "grading badges")

for old, new in [
    ('bg-emerald-950/60 text-emerald-200 border border-emerald-400/40', 'bg-[#1C2541] text-[#5BC0BE] border border-[#3A506B]'),
    ('bg-emerald-400 animate-pulse', 'bg-[#5BC0BE] animate-pulse'),
    ('text-emerald-100/90', 'text-slate-200'),
    ('border-b-4 border-antiqueGold sticky', 'border-b-2 border-[#3A506B] sticky'),
    ('bg-antiqueGold hover:bg-amber-600 text-white font-bold', 'bg-antiqueGold hover:bg-emeraldLight text-[#0B132B] font-extrabold'),
    ('dark:bg-emerald-900/40 dark:text-emerald-200', 'dark:bg-darkBg dark:text-goldLight'),
    ('bg-gradient-to-l from-antiqueGold via-amber-400 to-antiqueGold', 'bg-gradient-to-l from-antiqueGold via-goldLight to-antiqueGold'),
    (": 'bg-emeraldDeep dark:bg-antiqueGold text-white';", ": 'bg-emeraldDeep text-white dark:bg-antiqueGold dark:text-darkBg';"),
    ('bg-antiqueGold/35 dark:bg-antiqueGold/25 text-inherit', 'bg-antiqueGold/25 dark:bg-antiqueGold/20 text-inherit'),
]:
    if old in app:
        app = app.replace(old, new, 1)

app = replace_once(app, "DARK_MODE: 'mishkat_dark_mode_v2'", "DARK_MODE: 'mishkat_dark_mode_v3'", "dark-mode preference")
old_dark = """                if (localStorage.getItem(STORAGE_KEYS.DARK_MODE) === 'true') {
                    document.documentElement.classList.add('dark');
                }"""
new_dark = """                const savedDarkMode = localStorage.getItem(STORAGE_KEYS.DARK_MODE);
                // Dark ColorHunt palette is the first-visit default; users can still switch modes.
                if (savedDarkMode === null || savedDarkMode === 'true') {
                    document.documentElement.classList.add('dark');
                }"""
app = replace_once(app, old_dark, new_dark, "default dark mode")

for marker in ["const API_BASE = 'https://www.thaqalayn-api.net/api/v3';",
               "function buildExpandedSearchQuery(query)", "function fetchV3Pages(path",
               "function renderHadithsPage()", "btnDarkMode"]:
    if marker not in app:
        raise RuntimeError("Validation failed; missing " + marker)

payload = base64.b64encode(gzip.compress(app.encode("utf-8"), compresslevel=9, mtime=0)).decode("ascii")
size = math.ceil(len(payload) / len(PARTS))
for i, path in enumerate(PARTS):
    path.write_text(payload[i * size:(i + 1) * size], encoding="ascii")

index_path = ROOT / "index.html"
index = index_path.read_text(encoding="utf-8")
index = index.replace('content="#123a32"', 'content="#0B132B"')
index = index.replace('background:#f8f6f0;color:#173b32', 'background:#0B132B;color:#F1F5F7')
index = index.replace('border:4px solid #d9e2da;border-top-color:#1b6b52', 'border:4px solid #3A506B;border-top-color:#5BC0BE')
index = index.replace('color:#5b665f', 'color:#B8C8D2')
index, count = re.subn(r"        const palette = \x60[\s\S]*?        document\.close\(\);",
                       "        document.open();\n        document.write(html);\n        document.close();", index, count=1)
if count == 0 and "document.write(html);" not in index:
    raise RuntimeError("Could not remove the old injected CSS override")
index_path.write_text(index, encoding="utf-8")

print("Applied ColorHunt to the source app; payload segments:", [p.stat().st_size for p in PARTS])
