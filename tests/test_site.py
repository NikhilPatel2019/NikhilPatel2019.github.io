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
    got = {r.select(tag="th")[0].text().strip(): [li.text().strip() for li in r.select(tag="li")] for r in rows}
    assert list(got) == ["Languages", "Backend", "Frontend", "Databases", "Cloud & DevOps", "AI/GenAI", "Domain", "Practice"]
    for row, wants in {
        "Languages": ["TypeScript", "JavaScript", "Python", "Java", "SQL"],
        "Backend": ["FastAPI", "Node.js", "Express", "AdonisJS", "Laravel", "REST APIs"],
        "Practice": ["System design", "Technical mentoring"],
        "Frontend": ["React", "Redux", "HTML/CSS"],
        "Databases": ["PostgreSQL", "MySQL", "MongoDB", "Redis"],
        "Cloud & DevOps": ["Docker", "Jenkins CI/CD", "NGINX"],
        "AI/GenAI": ["OpenAI API", "LangChain", "Prompt engineering", "Tokenisation"],
    }.items():
        for want in wants:
            assert want in got[row], (row, want)
    assert all(len(items) >= 2 for items in got.values())
    assert "TypeScript" not in got["Frontend"]


ROLES = [
    ("Software Engineer II", "o2h Technology", "Mar 2026"),
    ("Software Engineer I", "o2h Technology", "Mar 2025"),
    ("Senior Software Engineer", "o2h Technology", "Mar 2024"),
    ("Associate Software Engineer II", "o2h Technology", "Mar 2023"),
    ("Associate Software Engineer I", "o2h Technology", "Feb 2022"),
    ("Full-stack Intern", "InfiniumDevIO", "Oct 2021"),
]


def test_experience_rows(doc):
    rows = doc.one(id="experience").select(tag="li", cls="rev")
    assert len(rows) == len(ROLES)
    for row, (role, company, start) in zip(rows, ROLES):
        assert row.one(cls="rev-role").text().strip() == role
        assert company in row.one(cls="rev-org").text()
        assert row.one(cls="rev-date").text().strip().startswith(start)
        assert 1 <= len(row.select(tag="li")) <= 4


def test_experience_names_clients_generically(doc):
    text = doc.one(id="experience").text()
    assert "global pharmaceutical client" in text
    assert "WriteRecruit" in text


def test_no_revision_letters(doc):
    assert doc.one(id="experience").select(cls="rev-mark") == []


def test_no_bragging_figures(doc):
    text = " ".join(doc.one(tag="main").text().split()).lower()
    for brag in ["promotion", "2–3 minutes", "30 s", "30 seconds", "4.8/5"]:
        assert brag not in text, brag


def test_lede_is_professional(doc):
    lede = " ".join(doc.one(cls="lede").text().split())
    assert "In my own time" not in lede
    assert "o2h Technology" in lede


def test_education(doc):
    edu = " ".join(doc.one(cls="education").text().split())
    for want in ["B.E. Computer Engineering", "Aditya Silver Oak Institute of Technology", "2017", "2021", "9.3"]:
        assert want in edu


def test_key_figures(doc):
    figs = doc.one(id="intro").one(cls="figures").select(tag="li")
    assert len(figs) == 4
    text = " ".join(" ".join(f.text().split()) for f in figs)
    for want in ["Life sciences", "LLM"]:
        assert want in text, want


def test_nav_matches_sections_in_order(doc):
    hrefs = [a.attrs["href"] for a in doc.one(tag="ul", id="nav-menu").select(tag="a")]
    assert hrefs == ["#experience", "#work", "#skills", "#contact"]
    order = [n.attrs["id"] for n in doc.one(tag="main").children if not isinstance(n, str) and n.tag == "section"]
    assert order == ["intro", "experience", "work", "skills", "contact"]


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


EMAIL = "nikhil.17.patel@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/nikhil-patel-312445149/"


def test_no_private_details(doc):
    text = doc.text().replace(EMAIL, "")
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    assert not re.search(r"\d[\d\s-]{9,}\d", text)
    hrefs = [a.attrs.get("href", "") for a in doc.select(tag="a")]
    assert not any(h.startswith("tel:") for h in hrefs)
    assert [h for h in hrefs if h.startswith("mailto:")] == [f"mailto:{EMAIL}"]


def test_contact_order(doc):
    hrefs = [a.attrs.get("href") for a in doc.one(id="contact").select(tag="a")]
    assert hrefs[:4] == [LINKEDIN, f"mailto:{EMAIL}", "https://x.com/its_nikhil_p", GH]


def test_title_scheme_note(doc):
    note = " ".join(doc.one(id="experience").one(cls="rev-note").text().split())
    assert "title" in note.lower() and "promot" not in note.lower()


def test_writerecruit_named_once(doc):
    assert doc.one(tag="main").text().count("WriteRecruit") == 1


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


def test_name_on_the_drawing(doc):
    assert "NIKHIL PATEL" in doc.one(id="intro").one(cls="fig").text()


def test_meta_description_is_professional(doc):
    desc = doc.one(tag="head").one(tag="meta", name="description").attrs["content"]
    assert "learning machine learning" not in desc and "React" in desc


def test_link_names_unique_and_arrows_silent(doc):
    for cls in ("code", "live"):
        names = [" ".join(t for t in [a.text()] if t).replace("↗", "").split() for a in doc.select(tag="a", cls=cls)]
        names = [" ".join(n) for n in names]
        assert len(names) == len(set(names)), names
    for a in doc.select(tag="a"):
        for ch in "↗↓":
            if ch in a.text():
                hidden = [n for n in a.walk() if n.attrs.get("aria-hidden") == "true" and ch in n.text()]
                assert hidden, a.text()


def test_styled_lists_keep_list_role(doc):
    for cls in ("revs", "parts", "items", "contact-links"):
        for n in doc.select(cls=cls):
            assert n.attrs.get("role") == "list", cls


def test_theme_toggle_has_no_pressed_state(doc):
    btn = doc.one(tag="button", cls="theme-toggle")
    assert "aria-pressed" not in btn.attrs and "aria-label" not in btn.attrs
    assert "aria-pressed" not in (ROOT / "js" / "site.js").read_text(encoding="utf-8")


def test_chatbot_description_says_how(doc):
    p5 = doc.one(id="work").select(tag="li", cls="part")[4]
    assert "FastAPI" in p5.one(cls="part-desc").text()
