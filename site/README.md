# Site

The course website is built with **MkDocs Material** from `mkdocs.yml`. The Markdown sources
live in `docs/`; this folder holds the theme assets.

```text
mkdocs.yml                      site configuration (nav, theme, extensions)
docs/                           Markdown sources (the pages)
docs/assets/css/extra.css       course styling (served: it lives under `docs_dir`)
site/                           this README only
site_build/                     generated output (git-ignored, do not edit)
```

The stylesheet must sit under `docs_dir` — MkDocs copies only that tree into the site, so a
file kept anywhere else is linked but never published (the Phase 7 audit found the CSS
returning 404 from every page for exactly that reason).

## Build and serve

```bash
./.venv/Scripts/python.exe -m mkdocs serve        # Windows
./.venv/bin/python -m mkdocs serve                # macOS / Linux
```

Then open <http://127.0.0.1:8000>.

Strict build, exactly what CI runs:

```bash
./.venv/Scripts/python.exe -m mkdocs build --strict
```

`--strict` turns warnings into errors, so a broken internal link or a page missing from the nav
fails the build. That is deliberate: the documentation is part of the assessed material.

## What is on the site

| Section | Pages |
|---|---|
| Home | course overview, start-here table |
| Start | learning roadmap, troubleshooting |
| Course | modules (13 + integrated labs), syllabus summary |
| Reference | 12 subject references (SE, OOP, SOLID, patterns, UML, testing, REST, FastAPI, architecture, microservices, distributed, system design) |
| Language | glossary, terminology |
| Reports | implementation report, coverage matrix, validation report, known limitations |

Labs, assignments, quizzes and notebooks are **not** duplicated on the site: they are
repository artefacts, and publishing answer keys on a public site would defeat their purpose.
The site links to them by repository path in the text.

## Deployment

`.github/workflows/deploy-pages.yml` builds the site and publishes it to GitHub Pages on a push
to the default branch. It runs the same strict build as CI, so a page that breaks the build
never reaches the published site.

Deployment is the repository owner's decision: the workflow exists and is documented, but this
repository was not pushed from the development environment, so Pages has never been enabled.
