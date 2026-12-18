# Portfolio Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build Nikhil Patel's one-page portfolio as an "engineering drawing" with a GPT-2-tokenised intro line, light by default with a remembered dark mode, ready for GitHub Pages.

**Architecture:** Static files only: `index.html` holds all content; `css/site.css` holds the drawing styles and two themes as CSS custom properties; `js/site.js` handles the theme switch, token tooltips and the phone menu. A pytest file parses the HTML to check the content contract. Look and behaviour are checked in the built-in browser.

**Tech Stack:** HTML, CSS, vanilla JS; self-hosted WOFF2 fonts; Python 3 + pytest + tiktoken (tests only, never shipped).

**Spec:** `docs/superpowers/specs/2026-12-17-portfolio-design.md`

## Global Constraints

- No framework, bundler, npm packages or build step. No third-party requests at runtime: every `src`/`href` that loads a resource is a relative local path.
- No phone number, address, email, location or employer anywhere on the page.
- Light theme is the default whatever the OS setting; dark is only reached through the switch and persisted in `localStorage` key `theme` (`"light"` | `"dark"`).
- Colours, exactly as in the spec table. Light: paper `#f6f7f9`, ink `#18202e`, muted `#5b6578`, grid `#e3e7ee`, accent `#2f52c8`, link = accent, tokens `#d9a441 #3f9b78 #c0695a #5f7fcf`. Dark: paper `#071417`, ink `#eef5f3`, muted `#93abab`, grid = ink at 5%, accent `#ff7f6b`, link `#74e0b8`, tokens `#ff7f6b #74e0b8 #f5d76e #9fb4ff`.
- Fonts: Familjen Grotesk 500 (intro and headings), IBM Plex Sans 300/400/600 (body), IBM Plex Mono 400/500 (labels, IDs, tooltips). Latin subset WOFF2 in `fonts/`.
- Intro sentence: `I build software end to end, and lately with LLMs.` GPT-2 ids: `40 1382 3788 886 284 886 11 290 16537 351 27140 10128 13` (13 tokens).
- Copy comes from the spec's Content section verbatim (project descriptions, skills rows, links).
- No horizontal scroll at 360 px width.
- Git pushes use HTTPS via `gh auth git-credential`. Creating the repo, pushing, enabling Pages and setting the profile website each need Nikhil's yes; they are **not** part of this plan.

## Review Focus

1. **Long names on a narrow phone:** `facebook-toa-graph-backend-demo` at 360 px must wrap or break, never push the page sideways → `overflow-wrap:anywhere` on part names, checked in Task 4 at 360 px.
2. **`localStorage` unavailable** (Safari private mode, blocked storage): the switch must still toggle for the current visit without throwing → `try/catch` around storage, checked in Task 3 by stubbing `localStorage.setItem` to throw.
3. **JavaScript disabled:** the page must still read fully in light mode, with tokens visible as underlined text and the nav as plain links → the menu is hidden only when JS adds `.js` to `<html>`, checked in Task 4.
4. **Touch and keyboard on tokens:** tapping a token shows its id, tapping elsewhere hides it, Tab reaches the tokens group, Escape closes → checked in Task 3.
5. **Résumé not yet supplied:** no visible link to a missing PDF → test `test_resume_links_hidden_until_file_exists` in Task 2.

---

### Task 1: Scaffold, fonts and content tests

**Files:**
- Create: `.gitignore` (ignores `.superpowers/`, `__pycache__/`, `.pytest_cache/`), `README.md` (what it is, how to preview: `python -m http.server 8080`)
- Create: `fonts/` with `familjen-grotesk-500.woff2`, `ibm-plex-sans-300.woff2`, `ibm-plex-sans-400.woff2`, `ibm-plex-sans-600.woff2`, `ibm-plex-mono-400.woff2`, `ibm-plex-mono-500.woff2`
- Create: `tests/test_site.py`

**Interfaces:**
- Produces: in `tests/test_site.py`, `parse_index() -> Node`, a small element tree built with the standard-library `html.parser`. `Node` has `.tag`, `.attrs: dict`, `.children`, `.text()` and `.select(tag=None, cls=None, id=None) -> list[Node]`. No third-party HTML library.

- [ ] **Step 1:** `git init` in `D:\Projects\Personal\portfolio`; add `.gitignore` and `README.md`.
- [ ] **Step 2:** Download the six fonts (Latin subset). Get each URL from `https://fonts.googleapis.com/css2?family=<Family>:wght@<w>` requested with a modern browser User-Agent so it returns WOFF2; take the `/* latin */` block's `src` URL on `fonts.gstatic.com`. Verify each file starts with the bytes `wOF2`.
- [ ] **Step 3: Write the failing tests** in `tests/test_site.py`:
  - `test_tokens_match_gpt2`: the spans in `.tokens` have `data-id` values equal to `tiktoken.get_encoding("gpt2").encode(SENTENCE)`, and their joined text equals `SENTENCE`.
  - `test_screen_reader_sentence`: an element with class `visually-hidden` contains `SENTENCE`; `.tokens` has `aria-hidden="true"`.
  - `test_projects_in_order`: rows in `#work` have IDs `P-01`…`P-05` with names `hisaab, ml-from-scratch, simple-token-visualiser, facebook-toa-graph-backend-demo, personal-career-chatbot`; each has a code link `https://github.com/NikhilPatel2019/<name>`; only P-02 and P-03 have live links, equal to the spec URLs.
  - `test_skills_rows`: `#skills` table rows are Languages, Frontend, Backend, AI/ML with the spec's items.
  - `test_contact_links`: `#contact` links to `https://x.com/its_nikhil_p` and `https://github.com/NikhilPatel2019`.
  - `test_no_third_party_resources`: every `<link href>`, `<script src>` and `<img src>` is relative; `css/site.css` has no `http` inside `url(...)`.
  - `test_no_private_details`: page text has no `@` email pattern, no run of 10+ digits, no `tel:` link.
  - `test_light_is_default`: `<html>` has `data-theme="light"`; the inline head script only switches to dark when `localStorage.getItem('theme') === 'dark'` (assert the substring) and never reads `prefers-color-scheme`.
  - `test_local_assets_exist`: every relative `href`/`src` in the page resolves to an existing file.
  - `test_resume_links_hidden_until_file_exists`: for every `a[data-resume]`, if `nikhil-patel-resume.pdf` is missing it has the `hidden` attribute; if present it has no `hidden` and has `download`.
  - `test_meta`: `<title>`, `meta[name=description]`, `og:title`, `og:description`, `og:url = https://nikhilpatel2019.github.io/`, `twitter:card`, `link[rel=canonical]`, `link[rel=icon][href="favicon.svg"]`.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: all fail (no `index.html`).
- [ ] **Step 5:** Commit: `git add .gitignore README.md fonts tests docs && git commit -m "Scaffold portfolio: fonts, content tests"`.

### Task 2: Content (`index.html`, favicon)

**Files:**
- Create: `index.html`, `favicon.svg`

**Interfaces:**
- Produces, for Tasks 3–4 (class and attribute names are the contract):
  `html[data-theme]`; `.sheet` (frame) containing `header.bar` (`.brand`, `nav.nav` with `#nav-menu` list, `button.menu-toggle[aria-expanded][aria-controls="nav-menu"]`, `a.resume[data-resume]`); `main` with `section#intro` (`.fig`, `.tokens[aria-hidden] > span.tk[data-id]`, `.visually-hidden`, `p.hint`, `p.lede`, `.dim` with `span.dim-l`, `i`, `span.dim-r`), `section#work` (`ol.parts > li.part` with `.part-id`, `.part-name`, `.part-desc`, `.part-meta` holding `.tags` and links `a.code` / `a.live`), `section#skills` (`table.spec`), `section#contact` (links + `a.resume[data-resume]`); `footer.titleblock` with cells and `button.theme-toggle[aria-pressed]`. Corner marks are CSS pseudo-elements.

- [ ] **Step 1:** Write `index.html` to the contract above with the spec's copy. Head: meta tags, `<link rel="preload">` for the Familjen and Plex Sans 400 fonts, `css/site.css`, the inline theme script (reads `localStorage` in `try/catch`, sets `data-theme="dark"` only for `'dark'`, and adds class `js` to `<html>`), `js/site.js` with `defer`. Generate the 13 token spans from tiktoken output (leading spaces inside the following span). Hint text: `13 tokens · GPT-2 · <span class="hint-verb">hover</span> a word`. Both résumé links carry `hidden`.
- [ ] **Step 2:** `favicon.svg`: a 32×32 frame with corner ticks and an `N`, ink `#18202e` on `#f6f7f9`.
- [ ] **Step 3:** Run `python -m pytest tests -q`. Expected: all pass (the CSS check passes trivially until Task 3; re-run there).
- [ ] **Step 4:** Commit: `git commit -m "Add page content and favicon" -- index.html favicon.svg`.

### Task 3: Styles and behaviour

**Files:**
- Create: `css/site.css`, `js/site.js`

**Interfaces:**
- Consumes: Task 2's class and attribute contract.
- Produces: `js/site.js` with `initTheme()`, `initTokens()`, `initMenu()` called on `DOMContentLoaded`; no globals besides those.

- [ ] **Step 1: `css/site.css`**, in this order: `@font-face` ×6 (`font-display:swap`); theme variables on `:root,[data-theme=light]` and `[data-theme=dark]` (`--paper --ink --muted --grid --accent --link --t1..--t4`); base and typography; the drawing (`.sheet` max-width ~1100 px, centred, 1 px ink border, graph-paper background with 24 px cells, `+` corner marks in the accent colour, header rule); the intro (headline `clamp(1.75rem, 4.5vw, 3.25rem)`, `.tk` 2 px underline cycling `--t1..--t4` by `nth-child(4n+k)`, `.tk.on` tint plus a tooltip `::after{content:"id " attr(data-id)}`); the dimension line with end ticks; the parts list as a 3-column grid; the spec table; the title block as a 4-cell grid; focus rings (`outline:2px solid var(--accent)`); `@media (max-width:640px)` stacking per the spec plus `overflow-wrap:anywhere` on `.part-name`; `.js` gates for the collapsed menu; `prefers-reduced-motion` turns off transitions.
- [ ] **Step 2: `initTheme()`** toggles `data-theme` and `aria-pressed`, label `DARK` / `LIGHT`, and saves to `localStorage` inside `try/catch`.
- [ ] **Step 3: `initTokens()`** shows a token's id on mouse hover, tap (`pointerdown`) and focus. `.tokens` gets `tabindex="0"`; arrow keys move between tokens while it has focus; Escape and tapping outside clear `.on`. Set `.hint-verb` text to `tap` when `matchMedia('(hover: none)')` matches.
- [ ] **Step 4: `initMenu()`** toggles `aria-expanded` and `.open` on the nav below 640 px; Escape and clicking a link close it.
- [ ] **Step 5:** Run `python -m pytest tests -q`. Expected: all pass.
- [ ] **Step 6:** Serve with `python -m http.server 8080` (background) and open `http://localhost:8080/` in the built-in browser. Check: no console errors and no failed requests. Clicking the switch flips the theme, and reloading keeps it. With `Storage.prototype.setItem` stubbed to throw (via the JS tool), the switch still flips and nothing is logged as an error. Hovering a token shows its id. Tab focuses the token group, arrows move, Escape clears.
- [ ] **Step 7:** Commit: `git commit -m "Add drawing styles, themes, token tooltips and menu" -- css js`.

### Task 4: Responsive and visual QA

**Files:**
- Modify: `css/site.css`, `index.html` only as fixes require.

- [ ] **Step 1:** In the built-in browser at 1280×800, screenshot both themes. Compare against the mockups `visual-style-v3.html` (G) and `dark-palette-v2.html` (2c). Check `document.documentElement.scrollWidth <= innerWidth`.
- [ ] **Step 2:** At 375×812 (the mobile preset) and 360 px, screenshot both themes. Check that nothing scrolls sideways, the P-04 name wraps, the ☰ menu opens and closes, a tap on a token shows its id and a tap elsewhere hides it, and the hint reads "tap a word".
- [ ] **Step 3:** Check contrast in both themes with a JS snippet that computes WCAG ratios for ink/paper, muted/paper, accent/paper and link/paper. Expected: muted and links ≥ 4.5; accent ≥ 3 where it's used only for large or label text, otherwise ≥ 4.5. Adjust only muted or accent shades if a ratio fails, and note it.
- [ ] **Step 4:** With JS disabled (load the page with the `.js` class removed, and the menu shown as plain links), confirm the page reads fully in light mode.
- [ ] **Step 5:** Reset the viewport to desktop. Run `python -m pytest tests -q` (pass). Commit fixes: `git commit -m "Responsive and contrast fixes" -- css index.html`.
