# -*- coding: utf-8 -*-
"""Bài dự án theo khung mẫu (bố cục trang dự án của daivietjsc.com.vn).

Bài nào có file data/projects/<slug>.json thì trang bài dựng theo khung này thay cho bố cục
bài viết thường. File đó liệt kê các khối theo thứ tự (context, problem, products, results,
gallery) và các khối {"type": "smart", ...} lấy nguyên một mục Smart content của bài: phần nào
bài không có dữ liệu cho khung thì dùng Smart content hiện tại của bài thay vào. Chữ trong
Smart content vẫn sửa được ở CMS như cũ.

CSS: html/assets/css/project.css, JS (carousel ảnh): html/assets/js/project.js.
"""
import json
import re
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIR = ROOT / "data" / "projects"
PROJECT_VER = "20261213g"  # tăng khi sửa assets/css/project.css hoặc assets/js/project.js


def esc(v) -> str:
    return escape(str(v or ""), quote=True)


def load(slug: str):
    f = PROJECT_DIR / f"{slug}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


ICONS = {
    "speed": '<path d="M6 34a20 20 0 1 1 36 0"/><path d="M24 30l9-11"/><circle cx="24" cy="31" r="2.5"/><path d="M10 27h3M35 27h3M24 13v3M14 18l2 2M34 18l-2 2"/>',
    "box": '<path d="M24 5l17 9v20l-17 9-17-9V14z"/><path d="M7 14l17 9 17-9M24 23v20"/><path d="M15.5 9.5l17 9"/>',
    "stone": '<path d="M5 31l7-16 13-7 13 5 6 14-8 13H12z"/><path d="M12 15l9 12 17-14M21 27l-9 13M21 27l15 13"/>',
    "calendar": '<rect x="6" y="9" width="30" height="27" rx="3"/><path d="M6 17h30M14 5v8M28 5v8"/><circle cx="35" cy="35" r="8"/><path d="M35 31v4l3 2"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M7.5 12.5l3 3 6-6.5"/>',
}


def icon(name: str, cls: str, box: str = "0 0 48 48") -> str:
    return (f'<svg class="{cls}" viewBox="{box}" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def heading(title: str) -> str:
    return f'<h2 class="pj-h">{esc(title)}</h2>'


def ul(items) -> str:
    return '<ul class="pj-list">' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>"


# ---------------------------------------------------------------- Smart content pieces
def smart_parts(smart_html: str):
    """Smart content -> (intro_html, [ (heading_inner_html, body_html), ... ]) theo thứ tự <section>."""
    soup = BeautifulSoup(smart_html or "", "html.parser")
    root = soup.select_one(".smc-root .smc-root") or soup.select_one(".smc-root") or soup
    intro, sections = [], []
    for el in list(root.children):
        name = getattr(el, "name", None)
        if name == "section":
            h = el.find(["h2", "h3"])
            head = ""
            if h:
                for b in h.select(".smc-badge"):
                    b.decompose()
                head = h.decode_contents().strip()
                h.decompose()
            sections.append((head, el.decode_contents().strip()))
        elif not sections and name and "smc-divider" not in (el.get("class") or []):
            intro.append(str(el))
    return "".join(intro), sections


def smart_wrap(html: str) -> str:
    return f'<div class="smc-root smc-a pj-smart">{html}</div>'


# ---------------------------------------------------------------- blocks
def b_context(b, img) -> str:
    items = "".join(f'<div class="pj-context-item"><h3>{esc(it["title"])}</h3>{ul(it["list"])}</div>' for it in b["items"])
    badge = f'<figcaption class="pj-badge">{esc(b["badge"])}</figcaption>' if b.get("badge") else ""
    return f"""<section class="pj-sec pj-context"><div class="container">{heading(b["title"])}
  <div class="pj-context-grid"><figure class="pj-context-media">{img(b["image"], b.get("image_alt", ""), lazy=False)}{badge}</figure>
  <div class="pj-context-text">{items}</div></div></div></section>"""


def b_problem(b, img) -> str:
    cards = "".join(f'<li class="pj-problem-card"><span class="pj-problem-num">{i:02d}</span><h3>{esc(c["title"])}</h3>{ul(c["list"])}</li>'
                    for i, c in enumerate(b["cards"], 1))
    bar = ""
    if b.get("bar_text"):
        bar = f'<div class="pj-problem-bar"><h3>{esc(b.get("bar_title") or "Bài toán đặt ra:")}</h3><p>{esc(b["bar_text"])}</p></div>'
    return f"""<section class="pj-sec pj-problem"><div class="container">{heading(b["title"])}
  <ol class="pj-problem-cards" style="--n:{len(b["cards"])}">{cards}</ol>{bar}</div></section>"""


def b_products(b, img) -> str:
    def media(p):
        if p.get("image"):
            return f'<span class="pj-product-media has-img">{img(p["image"], p["name"] + " " + p["size"])}<b>{esc(p["size"])}</b></span>'
        return f'<span class="pj-product-media"><b>{esc(p["size"])}</b></span>'
    items = "".join(f'<li class="pj-product">{media(p)}<h3>{esc(p["name"])}</h3></li>' for p in b["items"])
    note = f'<p class="pj-note">{esc(b["note"])}</p>' if b.get("note") else ""
    credits = ""
    if b.get("credits"):
        cr = "; ".join(f'<a href="{esc(c["url"])}" target="_blank" rel="noopener nofollow">{esc(c["text"])}</a>' for c in b["credits"])
        credits = f'<p class="pj-credit">Ảnh minh họa từ Wikimedia Commons (đã cắt khung): {cr}.</p>'
    return f"""<section class="pj-sec pj-products"><div class="container">{heading(b["title"])}
  <ul class="pj-product-list" style="--n:{len(b["items"])}">{items}</ul>{note}{credits}</div></section>"""


def b_results(b, img) -> str:
    stats = "".join(f'<li class="pj-stat">{icon(s.get("icon", "box"), "pj-ico")}<span class="pj-stat-label">{esc(s["label"])}</span>'
                    f'<strong class="pj-stat-value">{esc(s["value"])}</strong><span class="pj-stat-unit">{esc(s["unit"])}</span></li>'
                    for s in b["stats"])
    checks = ""
    if b.get("checks"):
        checks = '<ul class="pj-checks">' + "".join(f'<li>{icon("check", "pj-ico", "0 0 24 24")}<span>{esc(c)}</span></li>' for c in b["checks"]) + "</ul>"
    return f"""<section class="pj-sec pj-results"><div class="container">{heading(b["title"])}
  <ul class="pj-stats">{stats}</ul>{checks}</div></section>"""


def b_gallery(b, img, rel) -> str:
    items = "".join(f'<li class="pj-gallery-item"><a href="{esc(rel(g["src"]))}" target="_blank" rel="noopener">{img(g["src"], g.get("alt", ""))}</a></li>'
                    for g in b["images"])
    return f"""<section class="pj-sec pj-gallery"><div class="container">{heading(b["title"])}
  <div class="pj-carousel" data-pj-carousel style="--n:{len(b["images"])}"><ul class="pj-track" tabindex="0">{items}</ul>
  <div class="pj-nav"><button type="button" class="pj-btn" data-prev aria-label="Ảnh trước"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" class="pj-btn" data-next aria-label="Ảnh sau"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div></div></div></section>"""


def b_smart(b, intro, sections, to_page) -> str:
    if b.get("part") == "intro":
        return f'<section class="pj-sec pj-intro"><div class="container">{smart_wrap(to_page(intro))}</div></section>' if intro else ""
    n = int(b["section"])
    if not 1 <= n <= len(sections):
        print(f"  [project] Smart content không có mục {n} - bỏ qua")
        return ""
    head, body = sections[n - 1]
    title = b.get("title")
    h = heading(title) if title else f'<h2 class="pj-h">{to_page(head)}</h2>'
    cls = "pj-sec pj-smart-sec"
    if b.get("contact"):
        soup = BeautifulSoup(body, "html.parser")
        for c in soup.select(".smc-callout"):
            c.decompose()
        body = str(soup).strip()
        cls += " pj-contact-sec"
        inner = smart_wrap(to_page(body)) + to_page(contact_card(b["contact"]))
    elif b.get("layout") == "split":
        # chữ | ảnh. Ảnh lấy từ <figure> trong mục, hoặc "image" khai báo trong khối;
        # "image_side": "left" để ảnh nằm bên trái.
        soup = BeautifulSoup(body, "html.parser")
        figs = "".join(str(f.extract()) for f in soup.find_all("figure"))
        if b.get("image"):
            im = b["image"]
            cap = f"<figcaption>{esc(im['caption'])}</figcaption>" if im.get("caption") else ""
            figs = f'<figure class="smc-figure"><img src="/{esc(im["src"].lstrip("/"))}" alt="{esc(im.get("alt", ""))}">{cap}</figure>' + figs
        if figs:
            cls += " pj-split-sec"
            side = " pj-split--left" if b.get("image_side") == "left" else ""
            inner = (f'<div class="pj-split{side}"><div class="pj-split-text">{smart_wrap(to_page(str(soup).strip()))}</div>'
                     f'<div class="pj-split-media">{smart_wrap(to_page(figs))}</div></div>')
        else:
            inner = smart_wrap(to_page(body))
    else:
        inner = smart_wrap(to_page(body))
    return f'<section class="{cls}"><div class="container">{h}{inner}</div></section>'


CONTACT_ICONS = {
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/>',
    "quote": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
}


def contact_card(c: dict) -> str:
    """Thẻ liên hệ cuối bài: khẩu hiệu + tên công ty bên trái, các nút liên hệ bên phải."""
    btns = []
    for x in c.get("actions", []):
        ic = CONTACT_ICONS.get(x.get("icon", "phone"), CONTACT_ICONS["phone"])
        ext = ' target="_blank" rel="noopener"' if x["href"].startswith("http") else ""
        btns.append(f'<a class="pj-cbtn{" is-main" if x.get("main") else ""}" href="{esc(x["href"])}"{ext}>'
                    f'<svg viewBox="0 0 24 24" aria-hidden="true">{ic}</svg>'
                    f'<span><small>{esc(x["label"])}</small><b>{esc(x["value"])}</b></span></a>')
    return f"""<div class="pj-contact">
    <div class="pj-contact-copy"><p class="pj-contact-slogan">{esc(c.get("slogan", ""))}</p><p class="pj-contact-name">{esc(c.get("name", ""))}</p></div>
    <div class="pj-contact-actions">{"".join(btns)}</div></div>"""


DARK = {"results"}


def render(cfg: dict, *, post: dict, smart_html: str, crumbs_html: str, rel, to_page, image_size) -> str:
    """HTML phần <main> của bài dự án. rel(path)->url tương đối; to_page(html) = build.cms_body."""
    def img(src, alt, lazy=True):
        size = image_size(src)
        dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
        load = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
        return f'<img src="{esc(rel(src))}" alt="{esc(alt)}"{dims}{load}>'

    intro, sections = smart_parts(smart_html)
    hero = cfg.get("hero", {})
    lines = hero.get("title_lines") or [post["title"]]
    h1 = " <br>".join(esc(x) for x in lines)  # có dấu cách: mobile ẩn <br>
    hero_html = f"""    <section class="pj-hero">
      {img(hero.get("image") or post["thumb"], post["title"], lazy=False).replace("<img ", '<img class="pj-hero-bg" ', 1)}
      <div class="container pj-hero-in">{crumbs_html}<h1 class="pj-hero-title">{h1}</h1></div>
    </section>"""

    out, dark = [], []
    for b in cfg.get("blocks", []):
        t = b.get("type")
        if t == "smart":
            html = b_smart(b, intro, sections, to_page)
        elif t == "gallery":
            html = b_gallery(b, img, rel)
        elif t in ("context", "problem", "products", "results"):
            html = globals()["b_" + t](b, img)
        else:
            print(f"  [project] khối lạ '{t}' - bỏ qua")
            continue
        if not html:
            continue
        # các khối nền tối liền nhau gom vào một dải .pj-dark
        if t in DARK:
            dark.append(html)
            continue
        if dark:
            out.append('<div class="pj-dark">' + "".join(dark) + "</div>")
            dark = []
        out.append(html)
    if dark:
        out.append('<div class="pj-dark">' + "".join(dark) + "</div>")

    # gom các khối nền sáng liền nhau vào .pj-body
    body, light = [], []
    for h in out:
        if h.startswith('<div class="pj-dark">'):
            if light:
                body.append('<div class="pj-body">' + "\n".join(light) + "</div>")
                light = []
            body.append(h)
        else:
            light.append(h)
    if light:
        body.append('<div class="pj-body">' + "\n".join(light) + "</div>")
    return hero_html + "\n    <article class=\"pj\">\n" + "\n".join(body) + "\n    </article>"


def head_tags(depth: int) -> str:
    return f'<link rel="stylesheet" href="{"../" * depth}assets/css/project.css?v={PROJECT_VER}">'


def body_tags(depth: int) -> str:
    return f'<script src="{"../" * depth}assets/js/project.js?v={PROJECT_VER}" defer></script>'
