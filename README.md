# nikhilpatel2019.github.io

Personal portfolio of Nikhil Patel, full-stack engineer. A single static page laid out as an
engineering drawing, with the intro line split into real GPT-2 tokens.

Plain HTML, CSS and a little JavaScript: no framework, no build step, no third-party requests.

## Preview locally

```sh
python -m http.server 8080
```

Then open http://localhost:8080/.

## Checks

```sh
python -m pytest tests -q   # needs pytest and tiktoken
```

## Résumé

The PDF is public. Use a version with **no phone number and no home address**.

Drop `nikhil-patel-resume.pdf` in the repo root and remove the `hidden` attribute from the two
`a[data-resume]` links in `index.html`. The tests check that both happen together.

Fonts: IBM Plex Sans, IBM Plex Mono and Familjen Grotesk, under the SIL Open Font License
(licence texts in `fonts/`).
