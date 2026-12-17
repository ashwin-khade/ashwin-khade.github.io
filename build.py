#!/usr/bin/env python3
"""Builds the website into _site/.  Run:  python3 build.py

posts/*.md     blog posts (files starting with _ are ignored)
drafts/*.md    unfinished posts: shown in the local preview, never uploaded
projects/*.md  entries on the projects page
pages/*.html   home, about, projects, blog, contact
photo/         put headshot.jpg (or .png / .webp) here
"""
import datetime as dt
import html
import os
import re
import shutil
import sys
from email.utils import format_datetime
from pathlib import Path
from string import Template

if sys.version_info < (3, 11):
    sys.exit("This needs Python 3.11 or newer.")
import tomllib

try:
    import markdown
except ImportError:
    sys.exit("One piece is missing. Run:  python3 -m pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
# Set by the GitHub workflow. Empty locally, where only relative links are used.
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
NAV = [("about", "About"), ("projects", "Projects"), ("blog", "Blog"), ("contact", "Contact")]
esc = html.escape


def fail(path, message):
    sys.exit(f"\nCould not build: {path.relative_to(ROOT)}\n  {message}\n")


def read_entry(path):
    """Split a file into its 'key: value' header and its Markdown body."""
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    match = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)(.*)", text, re.S)
    if not match:
        fail(path, "It should start with a header between two --- lines. Copy posts/_template.md.")
    meta = {}
    for line in match[1].splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        if not sep:
            fail(path, f"This header line has no colon: {line}")
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip().lower()] = value
    if not meta.get("title"):
        fail(path, "The header needs a title.")
    meta["body"] = markdown.markdown(match[2], extensions=["extra", "sane_lists", "smarty"])
    return meta


def sources(folder):
    return [p for p in sorted((ROOT / folder).glob("*.md")) if not p.name.startswith("_")]


def load_posts():
    posts, seen = [], {}
    for path in sources("posts") + sources("drafts"):
        post = read_entry(path)
        post["is_draft"] = path.parent.name == "drafts" or post.get("draft", "").lower() in ("true", "yes")
        if post["is_draft"] and SITE_URL:  # drafts show in the local preview, never online
            print(f"  draft, left out: {path.name}")
            continue
        try:
            post["date"] = dt.date.fromisoformat(post.get("date", ""))
        except ValueError:
            fail(path, "The header needs a date written like 2026-12-31.")
        post["slug"] = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-")
        if not post["slug"]:
            fail(path, "Use English letters or numbers in the file name; it becomes the web address.")
        if post["slug"] in seen:
            fail(path, f"It would get the same web address as {seen[post['slug']]}. Rename one.")
        seen[post["slug"]] = path.name
        posts.append(post)
    return sorted(posts, key=lambda p: (p["date"], p["slug"]), reverse=True)


def load_projects():
    projects = []
    for path in sources("projects"):
        project = read_entry(path)
        project["slug"] = re.sub(r"^\d+-", "", path.stem)
        projects.append(project)
    return projects


def nice_date(date):
    return f"{date.day} {date:%B %Y}"


def post_date(post):
    label = ' <span class="draft">Draft, only in your preview</span>' if post["is_draft"] else ""
    return f'<time datetime="{post["date"]}">{nice_date(post["date"])}{label}</time>'


def closing(root=""):
    return Template((ROOT / "pages/_closing.html").read_text(encoding="utf-8")).substitute(root=root)


def post_list(posts, root=""):
    if not posts:
        return '<p class="muted">The first post is on its way.</p>'
    rows = []
    for p in posts:
        summary = f'<p>{esc(p["summary"])}</p>' if p.get("summary") else ""
        rows.append(
            f'<li>{post_date(p)}'
            f'<div><h3><a href="{root}blog/{p["slug"]}.html">{esc(p["title"])}</a></h3>{summary}</div></li>')
    return f'<ul class="post-list">{"".join(rows)}</ul>'


def project_list(projects):
    return "".join(
        f'<article class="project" id="{esc(p["slug"])}">'
        f'<div class="project-meta"><p class="result">{esc(p.get("result", ""))}</p>'
        f'<p>{esc(p.get("context", ""))}</p></div>'
        f'<div class="prose"><h3>{esc(p["title"])}</h3>{p["body"]}</div></article>'
        for p in projects)


def featured_list(projects):
    rows = "".join(
        f'<li><a href="projects.html#{esc(p["slug"])}"><span class="result">{esc(p.get("result", ""))}</span>'
        f'<span class="feature-title">{esc(p["title"])}</span>'
        f'<span class="feature-text">{esc(p.get("summary", ""))}</span></a></li>'
        for p in projects if p.get("featured", "").lower() in ("true", "yes"))
    return f'<ul class="features">{rows}</ul>'


def prepare_photo():
    """Copy the headshot, shrunk and without hidden data such as GPS location."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        for source in (ROOT / "photo").glob("*"):
            if source.name.lower() != f"headshot.{ext}":
                continue
            try:
                from PIL import Image, ImageOps
            except ImportError:
                sys.exit("One piece is missing. Run:  python3 -m pip install -r requirements.txt")
            image = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
            image.thumbnail((1000, 1250))
            clean = Image.new("RGB", image.size)
            clean.paste(image)
            clean.save(OUT / "headshot.jpg", quality=86, optimize=True)
            return clean.size
    return None


def write_page(name, title, body, *, root="", active="", description=""):
    nav = "".join(
        f'<a href="{root}{slug}.html"{" aria-current=page" if slug == active else ""}>{label}</a>'
        for slug, label in NAV)
    description = description or SITE["description"]
    head = ""
    if SITE_URL and name != "404.html":
        url = f"{SITE_URL}/{'' if name == 'index.html' else name}"
        head = (f'<link rel="canonical" href="{esc(url)}"><meta property="og:url" content="{esc(url)}">'
                f'<meta property="og:image" content="{esc(SITE_URL)}/share.png">'
                f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                f'<meta property="og:image:alt" content="{esc(SITE["name"])}, {esc(SITE["role"])}">'
                f'<meta name="twitter:card" content="summary_large_image">'
                f'<link rel="alternate" type="application/rss+xml" title="{esc(SITE["name"])}" href="{root}feed.xml">')
    page = Template((ROOT / "pages/_layout.html").read_text(encoding="utf-8")).substitute(
        title=esc(title), description=esc(description), head=head, nav=nav, root=root, body=body,
        name=esc(SITE["name"]), role=esc(SITE["role"]), email=esc(SITE["email"]), linkedin=esc(SITE["linkedin"]),
        year=dt.date.today().year)
    target = OUT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8")


def write_feeds(posts, names):
    items = "".join(
        f'<item><title>{esc(p["title"])}</title><link>{SITE_URL}/blog/{p["slug"]}.html</link>'
        f'<guid>{SITE_URL}/blog/{p["slug"]}.html</guid>'
        f'<pubDate>{format_datetime(dt.datetime.combine(p["date"], dt.time(), dt.timezone.utc))}</pubDate>'
        f'<description>{esc(p.get("summary", ""))}</description></item>' for p in posts)
    (OUT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(SITE["name"])}</title>'
        f'<link>{SITE_URL}/</link><description>{esc(SITE["description"])}</description>{items}</channel></rss>',
        encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE_URL}/{n}</loc></url>" for n in names)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")


def main():
    posts, projects = load_posts(), load_projects()
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT, ignore=shutil.ignore_patterns(".DS_Store"))
    size = prepare_photo()
    photo = (f'<img class="portrait" src="headshot.jpg" width="{size[0]}" height="{size[1]}" '
             f'alt="Portrait of {esc(SITE["name"])}">') if size else ""
    values = dict(
        photo=photo, photo_class="has-photo" if size else "",
        name=esc(SITE["name"]), email=esc(SITE["email"]), linkedin=esc(SITE["linkedin"]),
        featured=featured_list(projects),
        ai_projects=project_list([p for p in projects if p.get("group") == "ai"]),
        other_projects=project_list([p for p in projects if p.get("group") != "ai"]),
        closing=closing(), latest=post_list(posts[:3]), posts=post_list(posts))

    for slug, label in [("index", "")] + NAV:
        body = Template((ROOT / f"pages/{slug}.html").read_text(encoding="utf-8")).substitute(values)
        title = f'{label or SITE["role"]} | {SITE["name"]}'
        write_page(f"{slug}.html", title, body, active=slug)

    for p in posts:
        body = (f'<article class="wrap post"><header><a class="back" href="../blog.html">All posts</a>'
                f'<h1>{esc(p["title"])}</h1>{post_date(p)}</header>'
                f'<div class="prose">{p["body"]}</div></article>{closing("../")}')
        write_page(f'blog/{p["slug"]}.html', f'{p["title"]} | {SITE["name"]}', body,
                   root="../", active="blog", description=p.get("summary", ""))

    write_page("404.html", f'Page not found | {SITE["name"]}',
               '<section class="wrap page-head"><h1>This trail ends here.</h1>'
               f'<p class="lede">That page doesn\'t exist. <a href="{SITE_URL}/index.html">Go to the home page</a>.</p></section>',
               root=f"{SITE_URL}/" if SITE_URL else "")
    if SITE_URL:
        write_feeds(posts, ["", *(f"{s}.html" for s, _ in NAV), *(f'blog/{p["slug"]}.html' for p in posts)])
    print(f"Built {len(posts)} post(s) and {len(projects)} project(s) into _site/"
          + ("" if size else "  (no headshot in photo/ yet)"))


if __name__ == "__main__":
    main()
