# Portfolio site — design

Date: 2026-12-17 · Owner: Nikhil Patel (GitHub `NikhilPatel2019`) · Folder: `D:\Projects\Personal\portfolio`

## Intent

Replace the 2021 student portfolio (`NikhilPatel2019/Nikhil_Patel`, being deleted) with a current one-page site.
It is for anyone who looks Nikhil up: recruiters, hiring managers, other engineers coming from X or GitHub.
They should understand in under a minute what he builds and how he thinks, and be able to open the projects.

Nikhil's brief on the look: clean, minimal, professional, and "cool", but it must **not** look like a generic
AI-generated template (no Inter or system-font look, no serif+mono "editorial" default, no gradient text,
pill badges or glassy cards). It should read as built by a professional designer-developer. It must work well on phones.

## Goals

- One page: intro, five featured projects, skills, contact, and a résumé download (added by Nikhil on approval).
- A distinctive visual identity: **an engineering drawing** (system design) with **an intro line split into LLM tokens** (his LLM work and his token visualiser).
- Light mode is the default; dark mode is available through a switch and remembered.
- Fully responsive, from 360 px phones up to wide desktops.
- Fast and dependency-free: static files, nothing to install, nothing to rot.

## Non-goals

- No blog or writing section, contact form, analytics or cookie banner.
- No framework, bundler, npm packages or build step.
- No phone number, address, email, location or employer.

## Anti-goals (failure even if it "works")

- It looks like a template or an AI demo.
- It feels gimmicky: the drawing and token ideas must support the content, not get in the way of reading it.
- Text with poor contrast in either mode, or a layout that breaks or scrolls sideways on a phone.

## Constraints

- Hosted on GitHub Pages as plain static files. The planned repo is `NikhilPatel2019.github.io`, which serves at `https://nikhilpatel2019.github.io/`.
  The existing project sites `/ml-from-scratch/` and `/simple-token-visualiser/` keep working under that domain.
- **Creating the GitHub repo, enabling Pages and setting the profile website field each need Nikhil's explicit yes, asked at the time.**
- Git pushes must use HTTPS with `gh auth git-credential`, because SSH doesn't work in this shell.
- The site makes no third-party requests at runtime: fonts are self-hosted.

## Approaches considered

| Approach | Trade-off | Decision |
|---|---|---|
| **A. Hand-written HTML + CSS + a little JS, no build** | Nothing to maintain, works for years; a future blog would mean writing HTML or migrating | **Chosen.** The page is small and rarely changes |
| B. Astro, built and deployed by GitHub Actions | Components and Markdown posts; Node packages and a build workflow to keep alive | Rejected: too much machinery for one page |
| C. React single-page app | Heavy JS for static content | Dropped |

Visual directions explored, in order: editorial, dark glow, bento → Swiss index, spec sheet (E), tokenised (F).
Nikhil liked E and F, picked the combination, and chose **G (light drawing) as the default, H (dark drawing) as dark mode**,
with dark palette **2c "Abyss & coral"**. The mockups are kept in `.superpowers/brainstorm/` (`visual-style-v3.html`, `dark-palette-v2.html`).

## Decided design

### Concept
The page is one engineering "sheet": a hairline-framed drawing on faint graph paper, with corner registration marks (`+`),
monospace callout labels (`FIG. 1 — FULL-STACK ENGINEER`), a dimension line spanning the stack,
the projects as a numbered **parts list** (`P-01`…`P-05`), and a **title block** at the foot
(`DRAWN BY N. PATEL · REV 2026.12 · SHEET 1 / 1`), which also holds the light/dark switch.

### Typography (self-hosted WOFF2, OFL licence)
- **Familjen Grotesk** 500: intro line and section headings.
- **IBM Plex Sans** 300/400/600: body text.
- **IBM Plex Mono** 400/500: labels, IDs, the title block and tags.
- **Martian Mono**: dropped (builder's call). Tooltips use IBM Plex Mono, which saves a font file.
- Font files: WOFF2 downloaded from Google Fonts (fonts.gstatic.com), Latin subset only. Nikhil approved this download as part of approving this design.

### Colours (CSS custom properties, switched by `data-theme` on `<html>`)

| Role | Light (G, default) | Dark (2c, Abyss & coral) |
|---|---|---|
| Background ("paper") | `#f6f7f9` | `#071417` |
| Ink (text, frame, rules) | `#18202e` | `#eef5f3` |
| Muted text | `#5b6578` | `#93abab` |
| Grid lines | `#e3e7ee` | ink at ~5% |
| Accent (labels, IDs, dimension line) | `#2f52c8` | `#ff7f6b` |
| Links | accent | `#74e0b8` |
| Token underline 1–4 | `#d9a441` `#3f9b78` `#c0695a` `#5f7fcf` | `#ff7f6b` `#74e0b8` `#f5d76e` `#9fb4ff` |

All text and background pairs must meet WCAG AA (4.5:1 for body text, 3:1 for large text). Token underlines are decorative.

### Content (wording based on the profile README at `NikhilPatel2019/NikhilPatel2019`)

1. **Header bar** inside the frame: `N. PATEL` on the left; `WORK · SKILLS · CONTACT` anchor links on the right (a ☰ menu on phones).
2. **Intro (FIG. 1)**: the tokenised line *"I build software end to end, and lately with LLMs."*, a hint line (`13 tokens · GPT-2 · hover a word`, or `tap a word` on touch screens)
   (the real count is 13: GPT-2 splits "LLMs" into "LL" + "Ms", a nice detail worth keeping) then a short paragraph: full-stack engineer working across JavaScript, TypeScript and Python; building with LLMs, learning machine learning from first principles,
   and studying how large systems are designed. Below that, the dimension line `JS · TS · PYTHON |——| LLMs · ML · SYSTEM DESIGN`.
3. **Parts list (Work)**, in this order. Each row has an ID, a name, a one-line description, tech tags and links:
   - P-01 **hisaab**: Self-hosted personal finance dashboard for India: statements, mutual funds, shares, tax and goals. Your data never leaves your machine. Python · FastAPI · TypeScript. Code ↗
   - P-02 **ml-from-scratch**: A machine learning curriculum for engineers with no maths background. Build it by hand, then learn the library. Python. Live ↗ (https://nikhilpatel2019.github.io/ml-from-scratch/) · Code ↗
   - P-03 **simple-token-visualiser**: Interactive demo of how LLMs split text into tokens. TypeScript. Live ↗ (https://nikhilpatel2019.github.io/simple-token-visualiser/) · Code ↗
   - P-04 **facebook-toa-graph-backend-demo**: A minimal implementation of Facebook's TAO paper: objects, associations and Redis caching. Node.js · Redis. Code ↗
   - P-05 **personal-career-chatbot**: An AI chatbot that answers questions about my career. TypeScript · LLM. Code ↗
   Code links go to `https://github.com/NikhilPatel2019/<repo>`.
4. **Skills (specifications)**: a spec table with Languages (TypeScript, JavaScript, Python, Java), Frontend (React, HTML/CSS),
   Backend (Node.js, Express, FastAPI, Redis, MongoDB, NGINX) and AI/ML (LLM APIs, tokenisation, ML fundamentals).
5. **Contact**: X (`https://x.com/its_nikhil_p`) and GitHub (`https://github.com/NikhilPatel2019`), plus the résumé download.

### Résumé download
- The file is served as `/nikhil-patel-resume.pdf`, linked with the `download` attribute, and labelled like a drawing attachment: `RÉSUMÉ · PDF ↓`.
- It appears in two places: the header bar (right-hand end, styled as an outlined accent link so it's the one call to action) and the contact section. On phones it stays visible in the header next to ☰.
- **Nikhil provides the PDF.** It must be a version without phone number or home address, because it will be public. Until the file exists, the build hides both links: a `data-resume` flag in the HTML, removed when the file is added.
6. **Title block** (footer): drawn by, revision, sheet, and the theme switch.

### The tokenised intro line
- Tokens come from the **GPT-2 tokenizer** (`tiktoken`, encoding `gpt2`), the one used in *Build a Large Language Model (From Scratch)*,
  which the token visualiser is based on. Compute the ids once, offline (`tiktoken` is already installed here, with the GPT-2 vocabulary cached; ids: 40, 1382, 3788, 886, 284, 886, 11, 290, 16537, 351, 27140, 10128, 13), and write them into the HTML as `data-id` attributes. Nothing is tokenised at runtime.
- Each token is an inline `<span>` with a 2 px coloured underline, cycling through the 4 token colours. Leading spaces belong to the following token, as in GPT-2.
- Hovering, or tapping or focusing on touch screens, shows a small tooltip with the token id and tints the token. The hint text names the tokenizer (e.g. `12 tokens · GPT-2 · hover a word`), using the real count.
- Screen readers get the sentence as one plain line: the spans are inside an element with `aria-hidden="true"`, next to a visually hidden copy of the sentence.

### Theme
- Light by default, **whatever the operating system setting is** (Nikhil's choice).
- The switch in the title block toggles `data-theme="dark"` and saves the choice in `localStorage`. A tiny inline script in `<head>` applies the saved choice before first paint, so the page doesn't flash.

### Responsive behaviour
- Desktop: the sheet is centred with a max width of about 1100 px; the parts list has three columns (ID · name and description · tags and links).
- Phones (< 640 px): the frame margin shrinks, the intro line scales down with `clamp()`, the dimension line keeps only its left label,
  parts-list rows stack (ID, name, description, then tags and links on their own line), the title block cells stack, and the nav collapses into the ☰ menu.
- Nothing scrolls sideways at 360 px.

### Accessibility and polish
- Semantic landmarks (`header`, `main`, `section`s with headings, `footer`), visible focus styles, and `prefers-reduced-motion` respected (the only motion is short hover transitions).
- `<title>`, meta description, Open Graph and Twitter card tags, canonical URL, and an SVG favicon (a small `N` in a drawing frame or similar).

## Left to the builder
- Exact spacing, sizes and grid-cell size; the ☰ menu's behaviour; the favicon artwork.
- Whether to produce a 1200×630 Open Graph image (for example, a browser screenshot of a dedicated card); nice to have.
- File layout (suggested: `index.html`, `css/site.css`, `js/site.js`, `fonts/`, `favicon.svg`), plus a short `README.md` and a `.gitignore` that ignores `.superpowers/`.

## Done means
- The site runs from a local static server with no console errors or failed requests.
- It has been checked in a browser at desktop (about 1280 px) and phone (375 px) widths, in both themes. The token tooltips work with mouse and touch, and the theme choice survives a reload.
- Then, and only with Nikhil's yes at each step: create the repo, push, enable Pages, and set the profile website field.

## Addendum (2026-12-18): professional background

Requested by Nikhil after the first build: highlight his professional experience and what he did, and fill out the thin skills section.
Source: his base full-stack résumé.

- **Employer may be named on the website** (o2h Technology, InfiniumDevIO, the WriteRecruit product). The GitHub profile's company field stays blank. Client names stay anonymised ("a global pharmaceutical client").
- **Section order:** intro → experience → work (parts list) → skills → contact. The nav becomes Experience · Work · Skills · Contact.
- **Key figures strip** at the end of the intro: ~5 years shipping production software · 4 promotions at o2h · 4.8/5 client rating (WriteRecruit) · queries cut from 2–3 min to ~30 s.
- **Experience = "Revision history"**: a drawing's revision table, newest first. Each row has a rev mark, dates, the role and company, and 1–4 achievement lines. o2h rows: SE II (Mar 2026–now), SE I (Mar 2025–Mar 2026), Senior SE (Mar 2024–Mar 2025), Associate SE II (Mar 2023–Mar 2024), Associate SE I (Feb 2022–Mar 2023). Then Full Stack Intern, InfiniumDevIO (Oct 2021–Jan 2022). Education follows as one line: B.E. Computer Engineering, Aditya Silver Oak Institute of Technology, 2017–2021, CGPA 9.3/10.
- **Specifications**: 8 rows (Languages, Backend, Frontend, Databases, Cloud & DevOps, AI/GenAI, Domain, Delivery), with items rendered as individual ruled tags.
- **Intro paragraph** rewritten from the résumé summary.
- **Public résumé PDF**: a copy of the base résumé with the phone number and "Ahmedabad, India" removed (true redaction). Email, LinkedIn and "Open to relocate" stay.


## Addendum 2 (2026-12-18): review round

- Email (mailto) and LinkedIn added to Contact, LinkedIn first. Nikhil approved; they are already in the public résumé.
- A neutral note explains o2h's 2025 title change (SE I/II rank above Senior SE). No promotion counts.
- WriteRecruit is named once; later mentions say "the job-advert product".
