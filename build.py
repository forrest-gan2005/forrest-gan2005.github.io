#!/usr/bin/env python3
"""Build index.html and the blog pages from content.py, template.html, template-post.html and posts/.
Standard library only (Python 3.8+).

    python3 build.py           write index.html and blog/<slug>/index.html
    python3 build.py --check   fail if any page is out of date (writes nothing)
"""
import hashlib
import json
import os
import re
import sys
from html import escape

sys.dont_write_bytecode = True
import content as c  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MONTHS = "January February March April May June July August September October November December".split()


def path(name):
    return os.path.join(HERE, name)


def read(name):
    with open(path(name), encoding="utf-8") as f:
        return f.read()


def href(url):
    """A link target: a web or mail address, or a file that exists in this folder."""
    if not re.match(r"(https://|mailto:)", url) and not os.path.isfile(path(url)):
        raise SystemExit(f"content.py: {url!r} is neither an https:// or mailto: address nor a file in this folder")
    return escape(url)


def link(label, url):
    return f'<a href="{href(url)}">{escape(label)}</a>'


def rich(text):
    """Escape text, then apply **bold** and [label](url)."""
    # Never leave "I" at the end of a line. A span, not &nbsp;: Charter's no-break space is wider than its space.
    out = re.sub(r"\bI \w+", r'<span class="nowrap">\g<0></span>', escape(text, quote=False))
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{href(m.group(2))}">{m.group(1)}</a>', out)


def title(text):
    """Escape a title and keep its hyphenated words on one line."""
    return re.sub(r"\w+(?:-\w+)+", r'<span class="nowrap">\g<0></span>', escape(text, quote=False))


def plain(text):
    return re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", text.replace("**", ""))


def month(date, short=False):
    m = re.fullmatch(r"(\d{4})-(\d\d)(-\d\d)?", date)
    if not m or not 1 <= int(m.group(2)) <= 12:
        raise SystemExit(f"content.py: {date!r} should look like 2026-12 or 2026-12-20")
    name = MONTHS[int(m.group(2)) - 1]
    return f"{name[:3] if short else name} {m.group(1)}"


def section(ident, heading, body):
    return f'    <section aria-labelledby="{ident}">\n      <h2 id="{ident}">{heading}</h2>\n{body}\n    </section>'


def links(pairs):
    return " · ".join(link(label, url) for label, url in pairs)


def intro():
    p = c.PERSON
    contact = [("Email", "mailto:" + p["email"]), ("GitHub", p["github"])]
    contact += [(label, p[key]) for label, key in (("CV", "cv"), ("Google Scholar", "scholar")) if p.get(key)]
    line = " · ".join([links(contact)] + [f'<a href="{u}">{escape(l)}</a>' for l, u, shown in SITE_PAGES if shown()])
    photo = ""
    if p.get("photo"):
        photo = f'      <img class="photo" src="{href(p["photo"]["src"])}" alt="{escape(p["photo"]["alt"])}">\n'
    bio = "\n".join(f"      <p>{rich(t)}</p>" for t in c.BIO)
    return (f'    <section class="intro" aria-labelledby="name">\n{photo}      <h1 id="name">{escape(p["name"])}</h1>\n'
            f'{bio}\n      <p class="contact">{line}</p>\n    </section>')


def news():
    rows = "\n".join(f'        <li><time datetime="{escape(n["date"])}">{month(n["date"], short=True)}</time> '
                     f'<span>{rich(n["text"])}</span></li>'
                     for n in sorted(c.NEWS, key=lambda n: n["date"], reverse=True))
    return section("news", "News", f'      <ul class="news">\n{rows}\n      </ul>')


def figure(f):
    if "svg" in f:
        svg = read(f["svg"]).strip().replace("<svg ", f'<svg role="img" aria-label="{escape(f["alt"])}" ', 1)
        return "          <div class=\"figure\">\n" + "\n".join("            " + l for l in svg.splitlines()) + "\n          </div>\n"
    return f'          <div class="figure"><img src="{href(f["src"])}" alt="{escape(f["alt"])}" loading="lazy"></div>\n'


def publication(p):
    me = c.PERSON["name"]
    if me not in p["authors"]:
        raise SystemExit(f'content.py: {me} is not among the authors of {p["title"]!r}')
    # The owner's name stands out among co-authors; on its own there is nothing to tell apart.
    solo = len(p["authors"]) == 1
    authors = ", ".join(f"<strong>{escape(a)}</strong>" if a == me and not solo else escape(a) for a in p["authors"])
    month(p["date"])
    venue = f'<cite>{escape(p["venue"])}</cite>, {p["date"][:4]}' + (f' (<strong>{escape(p["note"])}</strong>)' if p.get("note") else "")
    summary = f'            <p class="summary">{rich(p["summary"])}</p>\n' if p.get("summary") else ""
    return (f'        <li>\n          <div class="text">\n            <h3><a href="{href(p["links"][0][1])}">{title(p["title"])}</a></h3>\n'
            f'            <p>{authors}</p>\n            <p>{venue} · {links(p["links"])}</p>\n{summary}          </div>\n'
            f'{figure(p["figure"]) if p.get("figure") else ""}        </li>')


def publications():
    out, first = [], True
    for heading, reviewed in (("Publications", True), ("Preprints", False)):
        items = [publication(p) for p in c.PUBLICATIONS if p["peer_reviewed"] is reviewed]
        if items:   # #research has been a link target since the first version of the site
            out.append(section("research" if first else heading.lower(), heading,
                               '      <ul class="papers">\n' + "\n".join(items) + "\n      </ul>"))
            first = False
    return out


def entries(items):
    return '      <ul class="entries">\n' + "\n".join(
        f'        <li><h3>{title(i["title"])}</h3>{" · " + links(i["links"]) if i.get("links") else ""}\n'
        f'          <p>{rich(i["summary"])}</p></li>' for i in items) + "\n      </ul>"


def blog_teaser(limit=3):
    """The newest posts on the homepage, with a link to the full list."""
    posts = sorted(c.POSTS, key=lambda p: p["date"], reverse=True)[:limit]
    rows = "\n".join(f'        <li><h3><a href="blog/{escape(p["slug"])}/">{title(p["title"])}</a></h3>\n'
                     f'          <p>{escape(p["subtitle"])}</p></li>' for p in posts)
    return section("blog", "Blog", f'      <ul class="entries">\n{rows}\n      </ul>\n'
                                   f'      <p class="more"><a href="blog/">All posts →</a></p>')


def education():
    return "\n".join(f'      <h3 class="row">{escape(e["place"])} <span class="when">{escape(e["years"])}</span></h3>\n'
                     f'      <p>{escape(e["detail"])}</p>' for e in c.EDUCATION)


# ---------------------------------------------------------------------------------------------------------------
# Blog posts: a small Markdown subset, enough for essays with figures.
#   ## heading · paragraphs · - lists · | tables | · ```fenced code``` · **bold** · *italic* · `code` · [link](url)
#   ![alt text](posts/figures/x.svg "caption") on its own line: an SVG is inlined so it follows the colour theme.

def inline(text):
    """Escape a line of Markdown and apply `code`, **bold**, *italic* and [label](url)."""
    codes = []
    def keep(m):
        codes.append(f"<code>{escape(m.group(1), quote=False)}</code>")
        return f"\x00{len(codes) - 1}\x00"
    out = escape(re.sub(r"`([^`]+)`", keep, text), quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)
    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{href(m.group(2))}">{m.group(1)}</a>', out)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], out)


def anchor(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def post_figure(alt, src, caption):
    if src.endswith(".svg"):
        art = read(src).strip().replace('xmlns="http://www.w3.org/2000/svg"', "").replace(
            "<svg ", f'<svg role="img" aria-label="{escape(alt)}" ', 1)
        art = re.sub(r"\s+>", ">", art, count=1)
    else:
        art = f'<img src="/{href(src)}" alt="{escape(alt)}" loading="lazy">'
    cap = f"\n        <figcaption>{inline(caption)}</figcaption>" if caption else ""
    return f"      <figure>\n{art}{cap}\n      </figure>"


def table(lines):
    cells = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines]
    if len(cells) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in cells[1]):
        raise SystemExit("posts: a table needs a header row and a |---| row")
    head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
    body = "\n".join("          <tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in cells[2:])
    return (f'      <div class="table"><table>\n        <thead><tr>{head}</tr></thead>\n        <tbody>\n{body}\n'
            f"        </tbody>\n      </table></div>")


def markdown(source):
    out, lines, i = [], source.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            lang, i, code = line[3:].strip(), i + 1, []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            if i == len(lines):
                raise SystemExit("posts: a ``` block is never closed")
            i += 1
            cls = f' class="language-{escape(lang)}"' if lang else ""
            out.append(f"      <pre><code{cls}>{escape(chr(10).join(code), quote=False)}</code></pre>")
        elif line.startswith("## "):
            h = line[3:].strip()
            out.append(f'      <h2 id="{anchor(h)}">{inline(h)}</h2>')
            i += 1
        elif m := re.fullmatch(r'!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)\s*', line):
            out.append(post_figure(m.group(1), m.group(2), m.group(3)))
            i += 1
        else:
            block = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("```", "## ", "![")):
                block.append(lines[i])
                i += 1
            if all(l.startswith("|") for l in block):
                out.append(table(block))
            elif all(l.startswith("- ") for l in block):
                out.append("      <ul>\n" + "\n".join(f"        <li>{inline(l[2:])}</li>" for l in block) + "\n      </ul>")
            else:
                out.append(f"      <p>{inline(' '.join(l.strip() for l in block))}</p>")
    return "\n".join(out)


def post_url(p):
    return c.PERSON["url"] + f"blog/{p['slug']}/"


def post_page(p, css_version):
    month(p["date"])
    me = c.PERSON["url"] + "#person"
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "@id": post_url(p), "url": post_url(p),
          "headline": p["title"], "description": p["subtitle"], "datePublished": p["date"], "inLanguage": "en",
          "author": {"@type": "Person", "@id": me, "name": c.PERSON["name"], "url": c.PERSON["url"]}}
    d = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", p["date"])
    if not d:
        raise SystemExit(f"content.py: the post {p['slug']!r} needs a full date such as 2026-12-25")
    slots = {"title": escape(p["title"]), "title_html": title(p["title"]), "subtitle": escape(p["subtitle"]),
             "name": escape(c.PERSON["name"]), "url": escape(post_url(p)), "date": p["date"],
             "date_human": f"{int(d.group(3))} {month(p['date'])}", "source": escape(p["source"]),
             "css_version": css_version, "body": markdown(read(p["source"])),
             "json_ld": json.dumps(ld, ensure_ascii=False, indent=2).replace("</", "<\\/")}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: slots[m.group(1)], read("template-post.html"))


# Pages of their own, linked from the end of the contact line while they have something to show.
# Publications or Projects can move here later in the same way.
SITE_PAGES = [("Blog", "blog/", lambda: bool(getattr(c, "POSTS", None)))]


def subpage(heading, intro_text, body, url):
    slots = {"heading": escape(heading), "intro": escape(intro_text), "name": escape(c.PERSON["name"]),
             "url": escape(url), "css_version": css_version(), "main": body}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: slots[m.group(1)], read("template-page.html"))


def blog_index():
    rows = "\n".join(
        f'        <li><h3 class="row"><a href="/blog/{escape(p["slug"])}/">{title(p["title"])}</a> '
        f'<time class="when" datetime="{p["date"]}">{month(p["date"], short=True)}</time></h3>\n'
        f'          <p>{escape(p["subtitle"])}</p></li>'
        for p in sorted(c.POSTS, key=lambda p: p["date"], reverse=True))
    return subpage("Blog", "Notes on research, including the parts that did not work.",
                   f'      <ul class="entries">\n{rows}\n      </ul>', c.PERSON["url"] + "blog/")

def json_ld():
    p, me = c.PERSON, c.PERSON["url"] + "#person"
    person = {"@type": "Person", "@id": me, "name": p["name"], "url": p["url"], "description": c.DESCRIPTION,
              "email": "mailto:" + p["email"],
              "affiliation": {"@type": "CollegeOrUniversity", "name": p["affiliation"], "url": "https://www.unsw.edu.au/"},
              "sameAs": [u for u in (p["github"], p.get("scholar")) if u], "knowsAbout": c.TOPICS}
    if p.get("photo"):
        person["image"] = p["url"] + p["photo"]["src"]
    graph = [{"@type": "ProfilePage", "@id": p["url"], "url": p["url"], "name": c.PAGE_TITLE, "inLanguage": "en",
              "dateModified": c.UPDATED, "mainEntity": {"@id": me}}, person]
    for x in c.PUBLICATIONS:
        a = {"@type": "ScholarlyArticle", "@id": x["links"][0][1], "headline": x["title"], "name": x["title"],
             "author": [{"@id": me} if n == p["name"] else {"@type": "Person", "name": n} for n in x["authors"]],
             "datePublished": x["date"], "url": x["links"][0][1],
             "creativeWorkStatus": "Published" if x["peer_reviewed"] else "Preprint"}
        if x["peer_reviewed"]:
            a["isPartOf"] = {"@type": "PublicationIssue", "name": x["venue"]}
        if x.get("summary"):
            a["description"] = plain(x["summary"])
        if x.get("arxiv"):
            a["identifier"] = {"@type": "PropertyValue", "propertyID": "arXiv", "value": x["arxiv"]}
        graph.append(a)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2).replace("</", "<\\/")


def css_version():
    return hashlib.sha256(read("style.css").encode()).hexdigest()[:8]


def pages():
    """Every generated file and its text."""
    out = {"index.html": build()}
    if getattr(c, "POSTS", None):
        out[os.path.join("blog", "index.html")] = blog_index()
    for p in getattr(c, "POSTS", []):
        out[os.path.join("blog", p["slug"], "index.html")] = post_page(p, css_version())
    return out


def build():
    parts = [intro()] + ([news()] if c.NEWS else []) + publications()
    if c.ONGOING:
        parts.append(section("ongoing", "Ongoing Research", entries(c.ONGOING)))
    if getattr(c, "POSTS", None):
        parts.append(blog_teaser())
    if c.PROJECTS:
        parts.append(section("projects", "Selected Projects", entries(c.PROJECTS)))
    if c.EDUCATION:
        parts.append(section("education", "Education", education()))
    slots = {"page_title": escape(c.PAGE_TITLE), "description": escape(c.DESCRIPTION), "name": escape(c.PERSON["name"]),
             "url": escape(c.PERSON["url"]), "css_version": css_version(),
             "json_ld": json_ld(), "main": "\n\n".join(parts), "updated": month(c.UPDATED)}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: slots[m.group(1)], read("template.html"))


if __name__ == "__main__":
    out = pages()
    if "--check" in sys.argv[1:]:
        stale = [n for n, page in out.items() if not os.path.exists(path(n)) or read(n) != page]
        if stale:
            raise SystemExit(f"out of date: {', '.join(stale)}: run python3 build.py")
        print("all pages are up to date")
    else:
        for name, page in out.items():
            os.makedirs(os.path.dirname(path(name)), exist_ok=True)
            with open(path(name), "w", encoding="utf-8") as f:
                f.write(page)
            print(f"wrote {name} ({len(page.encode()) / 1024:.1f} kB)")
