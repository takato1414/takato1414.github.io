"""Check generated bilingual pages and local resources with Python 3."""
import argparse
import json
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from unicodedata import normalize
from urllib.parse import unquote, urljoin, urlsplit


def normalized(value):
    return normalize("NFC", unquote(value))


def route(path, root):
    value = "/" + path.relative_to(root).as_posix()
    return normalized(value[:-10] if value.endswith("/index.html") else value)


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.count = Counter()
        self.links = []
        self.problems = []
        self.ids = set()
        self.redirect = False
        self.lang = ""
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.count[tag] += 1
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirect = True
        if tag == "style" or "style" in attrs:
            self.problems.append("inline style")
        if tag == "img" and "alt" not in attrs:
            self.problems.append("missing alt")
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.count["stylesheet"] += 1
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.problems.append("duplicate id " + attrs["id"])
            self.ids.add(attrs["id"])
        for key in ("src", "href"):
            if attrs.get(key):
                self.links.append(attrs[key])
        if attrs.get("srcset"):
            self.links.extend(s.split()[0] for s in attrs["srcset"].split(",") if s.strip())
        if tag == "meta" and attrs.get("property") == "og:image":
            self.links.append(attrs["content"])


def check(root, previous):
    files = {normalized("/" + p.relative_to(root).as_posix())
             for p in root.rglob("*") if p.is_file()}
    pages = {route(p, root): Page(p) for p in root.rglob("*.html")}
    errors = []
    counts = Counter()
    links = 0
    origin = "https://www.takatohorii.jp"
    if previous:
        for p in previous.rglob("*.html"):
            if route(p, previous) not in pages:
                errors.append("Missing old path " + route(p, previous))
    for path, page in pages.items():
        if page.redirect:
            counts["redirects"] += 1
            continue
        expected = "en" if path.startswith("/en/") or path in ("/exports/cv-en.html","/exports/counts-en.html") else "ja"
        counts[expected] += 1
        if page.lang != expected:
            page.problems.append("unexpected document language")
        for key in ("title", "main", "h1", "stylesheet"):
            if page.count[key] != 1:
                page.problems.append(f"expected one {key}, found {page.count[key]}")
        for href in page.links:
            url = urlsplit(urljoin(origin + path, href))
            if url.hostname not in {"www.takatohorii.jp", "takatohorii.jp"}:
                continue
            links += 1
            target = normalized(url.path)
            if target not in pages and target not in files:
                page.problems.append("missing " + href)
            if target in pages and url.fragment and normalized(url.fragment) not in pages[target].ids:
                page.problems.append("missing anchor " + href)
        errors.extend(f"{path} {e}" for e in page.problems)
    for prefix in ("/", "/en/"):
        index = root / prefix.strip("/") / "index.json"
        entries = json.loads(index.read_text(encoding="utf-8"))
        for entry in entries:
            url = normalized(entry["url"])
            if url not in pages or url.startswith("/en/") != (prefix == "/en/"):
                errors.append("invalid search target " + url)
        for suffix in ("", "research/", "experience/", "projects/", "publications/", "collaboration/", "blog/"):
            if prefix + suffix not in pages:
                errors.append("missing page " + prefix + suffix)
    print(dict(counts), "local references", links, "errors", len(errors))
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("--previous", type=Path, help="Optional previous build to check for dropped URLs")
    args = parser.parse_args()
    check(args.site, args.previous)
