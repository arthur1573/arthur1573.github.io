#!/usr/bin/env python3
"""生成站内搜索索引 search-index.json。

用法：在仓库根目录执行  python3 build_search_index.py
数据来源是 index.html 的目录结构（标题 / 链接 / 分组 / 日期），
正文取自对应的 .html 或 .txt 文件。
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMIT = 3000  # 每篇正文最多索引的字符数

ENTRY = re.compile(
    r'<li><a href="([^"]+)">(.+?)</a>'
    r'(?:<span class="ext">[^<]*</span>)?'
    r'(?:<span class="date">([^<]*)</span>)?</li>'
)
GROUP = re.compile(r'<h2 id="[^"]*">(.+?)(?:<span class="date">.*?</span>)?</h2>', re.S)


def strip_html(text: str) -> str:
    text = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', text)
    text = re.sub(r'(?is)<!--.*?-->', ' ', text)
    text = re.sub(r'(?s)<[^>]+>', ' ', text)
    text = html.unescape(text)
    text = re.sub(r'[ \t\u00a0]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n', text)
    return text.strip()


def read_text(path: Path) -> str:
    raw = path.read_text(encoding='utf-8', errors='replace')
    return strip_html(raw) if path.suffix == '.html' else raw


def main() -> None:
    page = (ROOT / 'index.html').read_text(encoding='utf-8')
    group_at = [(m.start(), re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip())
                for m in GROUP.finditer(page)]

    docs = []
    for m in ENTRY.finditer(page):
        href, title, date = m.group(1), m.group(2), (m.group(3) or '')
        if href.startswith(('http://', 'https://', '#')):
            continue
        target = ROOT / href.split('#')[0]
        if not target.is_file():
            continue
        group = ''
        for pos, name in group_at:
            if pos < m.start():
                group = name
        text = read_text(target)[:LIMIT]
        docs.append({
            'url': href,
            'title': re.sub(r'\s+', ' ', html.unescape(title)).strip(),
            'group': group,
            'date': date,
            'text': text,
        })

    # 首页只列了小说目录页，分章页按文件前缀补齐，否则章节正文搜不到
    for f in sorted(ROOT.glob('i_dont_believe_a_word_you_say_*.html')):
        if any(d['url'] == f.name for d in docs):
            continue
        raw = f.read_text(encoding='utf-8')
        h1 = re.search(r'<h1>(.*?)</h1>', raw, re.S)
        docs.append({
            'url': f.name,
            'title': re.sub(r'\s+', ' ', html.unescape(h1.group(1))).strip() if h1 else f.stem,
            'group': '小说 · 长篇',
            'date': '2026-12-28',
            'text': strip_html(raw)[:LIMIT],
        })

    out = ROOT / 'search-index.json'
    out.write_text(json.dumps(docs, ensure_ascii=False, separators=(',', ':')),
                   encoding='utf-8')
    print(f'索引 {len(docs)} 条，{out.stat().st_size / 1024:.0f} KB -> {out.name}')


if __name__ == '__main__':
    main()
