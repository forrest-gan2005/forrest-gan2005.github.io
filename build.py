#!/usr/bin/env python3
"""Build index.html from content.py and template.html. Standard library only (Python 3.8+).

    python3 build.py           write index.html
    python3 build.py --check   fail if index.html is out of date (writes nothing)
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
    photo = ""
    if p.get("photo"):
        photo = f'      <img class="photo" src="{href(p["photo"]["src"])}" alt="{escape(p["photo"]["alt"])}">\n'
    bio = "\n".join(f"      <p>{rich(t)}</p>" for t in c.BIO)
    return (f'    <section class="intro" aria-labelledby="name">\n{photo}      <h1 id="name">{escape(p["name"])}</h1>\n'
            f'{bio}\n      <p class="contact">{links(contact)}</p>\n    </section>')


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


def education():
    return "\n".join(f'      <h3 class="row">{escape(e["place"])} <span class="when">{escape(e["years"])}</span></h3>\n'
                     f'      <p>{escape(e["detail"])}</p>' for e in c.EDUCATION)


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


def build():
    parts = [intro()] + ([news()] if c.NEWS else []) + publications()
    if c.ONGOING:
        parts.append(section("ongoing", "Ongoing Research", entries(c.ONGOING)))
    if c.PROJECTS:
        parts.append(section("projects", "Selected Projects", entries(c.PROJECTS)))
    if c.EDUCATION:
        parts.append(section("education", "Education", education()))
    slots = {"page_title": escape(c.PAGE_TITLE), "description": escape(c.DESCRIPTION), "name": escape(c.PERSON["name"]),
             "url": escape(c.PERSON["url"]), "css_version": hashlib.sha256(read("style.css").encode()).hexdigest()[:8],
             "json_ld": json_ld(), "main": "\n\n".join(parts), "updated": month(c.UPDATED)}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: slots[m.group(1)], read("template.html"))


if __name__ == "__main__":
    page = build()
    if "--check" in sys.argv[1:]:
        current = read("index.html") if os.path.exists(path("index.html")) else ""
        if current != page:
            raise SystemExit("index.html is out of date: run python3 build.py")
        print("index.html is up to date")
    else:
        with open(path("index.html"), "w", encoding="utf-8") as f:
            f.write(page)
        print(f"wrote index.html ({len(page.encode()) / 1024:.1f} kB)")
