"""Content contract for the portfolio page (see docs/superpowers/specs)."""
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
SENTENCE = "I build software end to end, and lately with LLMs."
RESUME = "nikhil-patel-resume.pdf"
GH = "https://github.com/NikhilPatel2019"
PROJECTS = [
    "hisaab",
    "ml-from-scratch",
    "simple-token-visualiser",
    "facebook-toa-graph-backend-demo",
    "personal-career-chatbot",
]
LIVE = {
    "ml-from-scratch": "https://nikhilpatel2019.github.io/ml-from-scratch/",
    "simple-token-visualiser": "https://nikhilpatel2019.github.io/simple-token-visualiser/",
}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def select(self, tag=None, cls=None, id=None, **attrs):
        out = []
        for n in self.walk():
            if tag and n.tag != tag:
                continue
            if cls and cls not in n.classes():
                continue
            if id and n.attrs.get("id") != id:
                continue
            if any(k.replace("_", "-") not in n.attrs if v is True else n.attrs.get(k.replace("_", "-")) != v
                   for k, v in attrs.items()):
                continue
            out.append(n)
        return out

    def one(self, **kw):
        found = self.select(**kw)
        assert len(found) == 1, f"expected one {kw}, found {len(found)}"
        return found[0]


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root", {})

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse_index():
    assert INDEX.exists(), "index.html missing"
    b = TreeBuilder()
    b.feed(INDEX.read_text(encoding="utf-8"))
    return b.root


@pytest.fixture(scope="module")
def doc():
    return parse_index()


def test_tokens_match_gpt2(doc):
    tiktoken = pytest.importorskip("tiktoken")
    spans = doc.one(cls="tokens").select(tag="span", cls="tk")
    assert [int(s.attrs["data-id"]) for s in spans] == tiktoken.get_encoding("gpt2").encode(SENTENCE)
    assert "".join(s.text() for s in spans) == SENTENCE


def test_screen_reader_sentence(doc):
    assert doc.one(cls="tokens").attrs.get("aria-hidden") == "true"
    assert any(n.text().strip() == SENTENCE for n in doc.select(cls="visually-hidden"))


def test_projects_in_order(doc):
    parts = doc.one(id="work").select(tag="li", cls="part")
    assert [p.one(cls="part-id").text().strip() for p in parts] == [f"P-0{i}" for i in range(1, 6)]
    assert [p.one(cls="part-name").text().strip() for p in parts] == PROJECTS
    for p, name in zip(parts, PROJECTS):
        assert p.one(tag="a", cls="code").attrs["href"] == f"{GH}/{name}"
        live = p.select(tag="a", cls="live")
        if name in LIVE:
            assert [a.attrs["href"] for a in live] == [LIVE[name]]
        else:
            assert live == []


def test_skills_rows(doc):
    rows = doc.one(id="skills").one(tag="table", cls="spec").select(tag="tr")
    got = {r.select(tag="th")[0].text().strip(): " ".join(r.select(tag="td")[0].text().split()) for r in rows}
    assert list(got) == ["Languages", "Frontend", "Backend", "AI/ML"]
    for want in ["TypeScript", "JavaScript", "Python", "Java"]:
        assert want in got["Languages"]
    for want in ["React", "HTML/CSS"]:
        assert want in got["Frontend"]
    for want in ["Node.js", "Express", "FastAPI", "Redis", "MongoDB", "NGINX"]:
        assert want in got["Backend"]
    for want in ["LLM APIs", "tokenisation", "ML fundamentals"]:
        assert want in got["AI/ML"]


def test_contact_links(doc):
    hrefs = {a.attrs.get("href") for a in doc.one(id="contact").select(tag="a")}
    assert {"https://x.com/its_nikhil_p", GH} <= hrefs


def _resource_urls(doc):
    for n in doc.select(tag="link"):
        yield n.attrs.get("href", "")
    for n in doc.select(tag="script"):
        if "src" in n.attrs:
            yield n.attrs["src"]
    for n in doc.select(tag="img"):
        yield n.attrs.get("src", "")


def test_no_third_party_resources(doc):
    for url in _resource_urls(doc):
        if url == "https://nikhilpatel2019.github.io/":  # rel=canonical, not a fetch
            continue
        assert not re.match(r"^(https?:)?//", url), url
    css = ROOT / "css" / "site.css"
    if css.exists():
        assert not re.search(r"url\(\s*['\"]?(https?:)?//", css.read_text(encoding="utf-8"))


def test_no_private_details(doc):
    text = doc.text()
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    assert not re.search(r"\d[\d\s-]{9,}\d", text)
    assert not any(a.attrs.get("href", "").startswith(("tel:", "mailto:")) for a in doc.select(tag="a"))


def test_light_is_default(doc):
    html = doc.one(tag="html")
    assert html.attrs.get("data-theme") == "light"
    head_scripts = [s.text() for s in doc.one(tag="head").select(tag="script") if "src" not in s.attrs]
    assert any("localStorage.getItem('theme') === 'dark'" in s for s in head_scripts)
    assert "prefers-color-scheme" not in INDEX.read_text(encoding="utf-8")


def test_local_assets_exist(doc):
    urls = list(_resource_urls(doc)) + [a.attrs.get("href", "") for a in doc.select(tag="a")]
    for url in urls:
        if not url or re.match(r"^([a-z]+:|//|#)", url) or url == RESUME:
            continue
        assert (ROOT / url.split("#")[0]).exists(), url


def test_resume_links_hidden_until_file_exists(doc):
    links = doc.select(tag="a", data_resume=True)
    assert len(links) == 2
    present = (ROOT / RESUME).exists()
    for a in links:
        assert a.attrs.get("href") == RESUME
        assert ("hidden" in a.attrs) is not present
        if present:
            assert "download" in a.attrs


def test_meta(doc):
    head = doc.one(tag="head")
    assert head.one(tag="title").text().strip()
    assert head.one(tag="meta", name="description").attrs.get("content")
    for prop in ["og:title", "og:description"]:
        assert head.one(tag="meta", property=prop).attrs.get("content")
    assert head.one(tag="meta", property="og:url").attrs["content"] == "https://nikhilpatel2019.github.io/"
    assert head.one(tag="meta", name="twitter:card").attrs.get("content")
    assert head.one(tag="link", rel="canonical").attrs["href"] == "https://nikhilpatel2019.github.io/"
    assert head.one(tag="link", rel="icon").attrs["href"] == "favicon.svg"


def test_tokens_not_focusable():
    """The token row is aria-hidden, so nothing inside it may take keyboard focus."""
    js = (ROOT / "js" / "site.js").read_text(encoding="utf-8")
    assert "tabindex" not in js
    assert "tabindex" not in str([n.attrs for n in parse_index().one(cls="tokens").walk()]) 


def test_font_licences_ship_with_fonts():
    for name in ["OFL-IBMPlex.txt", "OFL-FamiljenGrotesk.txt"]:
        text = (ROOT / "fonts" / name).read_text(encoding="utf-8")
        assert "SIL OPEN FONT LICENSE" in text.upper()


def test_readme_warns_about_resume_privacy():
    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
    assert "phone number" in readme and "address" in readme


def test_intro_clips_token_tooltips():
    css = (ROOT / "css" / "site.css").read_text(encoding="utf-8")
    block = re.search(r"\.intro\s*\{([^}]*)\}", css)
    assert block and "overflow-x: clip" in block.group(1)
