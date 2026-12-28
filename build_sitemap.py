#!/usr/bin/env python3
"""从 index.html 的目录结构生成 sitemap.xml（URL 为无后缀形式，与 canonical 一致）。"""
import os, re, subprocess, datetime

BASE = "https://zhaoyatao.com/"
EXCLUDE = {"example.html", "404.html"}

def lastmod(f):
    try:
        d = subprocess.run(["git", "log", "-1", "--format=%ad", "--date=short", "--", f],
                           capture_output=True, text=True).stdout.strip()
        return d or datetime.date.today().isoformat()
    except Exception:
        return datetime.date.today().isoformat()

idx = open("index.html", encoding="utf-8").read()
pages = []
for l in re.findall(r'<li><a href="([^"#]+)"', idx):
    if l.endswith(".html") and os.path.isfile(l) and l not in EXCLUDE and l not in pages:
        pages.append(l)
for f in sorted(os.listdir(".")):
    if f.endswith(".html") and f not in EXCLUDE and f not in pages:
        pages.append(f)   # 首页未逐条列出的页面（如文章分章页）也要进 sitemap
for extra in ("index.html", "about.html", "search.html", "rp.html"):
    if extra not in pages and extra not in EXCLUDE:
        pages.append(extra)
pages.sort(key=lambda x: (x != "index.html", x))

rows = []
for p in pages:
    slug = "" if p == "index.html" else p[:-5]
    pri = "1.0" if p == "index.html" else ("0.3" if p in ("about.html", "search.html", "rp.html") else "0.7")
    rows.append(f"  <url><loc>{BASE}{slug}</loc><lastmod>{lastmod(p)}</lastmod><priority>{pri}</priority></url>")

xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
       + "\n".join(rows) + "\n</urlset>\n")
open("sitemap.xml", "w", encoding="utf-8").write(xml)
print(f"{len(pages)} 条 -> sitemap.xml")
