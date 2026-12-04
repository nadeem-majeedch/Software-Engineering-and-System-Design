# Phase 7 — Website and CI Audit

## 1. Site build

```text
$ python -m mkdocs build --strict
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: ...\site_build
INFO    -  Documentation built in 1.07 seconds
```

`--strict` promotes warnings to errors, so this proves every internal Markdown link resolves and
every page is reachable. It does **not** prove that the HTML is correct, that assets load, or that
the site is usable — which is why the rest of this document exists.

## 2. Link and asset check on the built HTML

Every `href`/`src` in every generated page was resolved against the output tree (789 links):

| Check | Result |
|---|---|
| Broken page links | **0** |
| Missing stylesheets/scripts | **24** — all `assets/css/extra.css` |
| Broken anchors | not checked automatically; navigation anchors were exercised in the browser |

The 24 missing stylesheets were a real defect: `mkdocs.yml` declares
`extra_css: assets/css/extra.css`, but the file lived in `site/assets/css/`, outside `docs_dir`,
which MkDocs never copies. Every page requested a stylesheet that 404s. **Fixed** by moving it to
`docs/assets/css/extra.css`; after the move the browser network log shows
`GET /assets/css/extra.css → 200 (Stylesheet)` and the table/Mermaid styling applies.

MkDocs does not warn about a missing `extra_css`, so `--strict` could not have caught this. Worth
knowing for every MkDocs project.

## 3. Visual inspection (previously "not verified")

`mkdocs serve` on `127.0.0.1:8123`, browsed with the browser panel:

| Page | Checked | Finding |
|---|---|---|
| Home (`/`) | layout, nav sidebar, TOC, table, code block, dark mode | renders correctly; instant navigation active; search box present |
| `course/modules/` | 13-module table, Mermaid block | table wraps long paths inside cells instead of overflowing (the custom CSS's job — which is how the 404 was noticed) |
| Module table (§ "The modules") | all 13 rows, reference links | links resolve to the expected pages |

Both light and dark palettes are configured with a toggle; the captured views used the system dark
preference and the indigo/teal scheme rendered with legible contrast. Nav structure matches
`mkdocs.yml`: Home, Start (2), Course (2), Reference (12), Language (2), Reports (4 → 11 after this
audit).

**Responsive layout.** Not tested at phone width. Material is responsive by design; the custom CSS
adds `overflow-x: auto` for tables and `.mermaid`, which are the two things that break narrow
layouts, but no viewport check was performed. Stated as a gap rather than a pass.

## 4. Accessibility

| Aspect | Finding |
|---|---|
| Heading hierarchy | one `h1` per page from the `#` title, `h2`/`h3` from `##`/`###`; TOC depths capped at 3 |
| Image alt text | the header logo is decorative and has no `alt`; the site has no content images (all diagrams are text/SVG) |
| Link text | descriptive ("Learning roadmap", "Capstone brief") rather than "click here" |
| Keyboard navigation | Material provides skip-link, focus styles and a keyboard-operable search; spot-checked visually, not driven by keyboard |
| Colour contrast | not measured; the palette is Material's default indigo/teal and the custom CSS only adds stripes at 3.5 % opacity |
| Language | `<html lang="en">` from `theme.language: en` |

No formal WCAG audit was performed. This is documented, not hidden.

## 5. Content published vs withheld

The site publishes `docs/` only. Notebooks, labs, assignments and quizzes are **not** published, and
the quiz answer keys deliberately are not — publishing them would defeat their purpose. The nav is
complete over `docs/**`: the validator's "no page is missing from the nav" check passes, which is
also why the seven Phase 7 reports had to be added to `mkdocs.yml` when they were written.

## 6. GitHub Actions — static audit

Both workflow files were read line by line and parsed as YAML. `actionlint` is not installed in
this environment and no workflow was executed; static review only.

### `validate-course.yml`

| Aspect | Finding |
|---|---|
| Triggers | `push` (all branches), `pull_request`, `workflow_dispatch` — sensible |
| Permissions | `contents: read` only — least privilege for a test job |
| Concurrency | `group: validate-${{ github.ref }}`, `cancel-in-progress: true` — correct |
| Runner/runtime | `ubuntu-latest`, Python 3.12, pip cache keyed on both requirements files |
| Steps | `build_notebooks.py --check` → `validate_course.py` → `pytest` → `mkdocs build --strict` — cheap structural checks before the full test suite |
| Notebook job | `needs: validate`, separate job, `timeout-minutes: 30`, uploads `tools/_all.out` with `if: always()` and `if-no-files-found: ignore` |
| Secrets | none referenced; nothing to leak to a fork's PR |
| Risk | `actions/upload-artifact@v4` on a path (`tools/_all.out`) that only exists if the runner writes it — `if-no-files-found: ignore` makes that safe |

### `deploy-pages.yml`

| Aspect | Finding |
|---|---|
| Trigger | `push` to `main` and `workflow_dispatch` — deployment cannot happen from a feature branch |
| Permissions | `contents: read`, `pages: write`, `id-token: write` — matches the OIDC-based Pages flow, scoped to the workflow |
| Ordering | `deploy` job `needs: build`; the build job runs `validate_course.py` then `mkdocs build --strict` **before** `upload-pages-artifact` — validation precedes publication |
| Artifact | `path: site_build`, which matches `site_dir` in `mkdocs.yml` — the one mismatch that would silently publish an empty site |
| Environment | `github-pages` with `url` from `deploy-pages` — the documented pattern |
| Concurrency | `group: pages`, `cancel-in-progress: false` — correct for deployments |
| Precondition | Pages must be enabled with "GitHub Actions" as the source; stated in the workflow comment and in `site/README.md` |

**Cross-workflow check.** `deploy-pages.yml` does not run the notebook execution job; a broken
notebook would not block a deployment (the structural validator and pytest still run). That is a
deliberate trade (deploy speed vs. 13 notebook runs) and is acceptable given `validate-course.yml`
runs on every push regardless.

**Not verified.** Whether these workflows succeed on GitHub. They have never executed: the
repository has no commits and no remote. Static review cannot catch runner-image differences,
action deprecations or Pages configuration mistakes — only a real run can.

## 7. Findings

| Severity | Item | Status |
|---|---|---|
| Medium | `extra_css` 404 on every page | Fixed, verified 200 |
| Low | 7 new reports would break the nav check if not added | Fixed (nav updated) |
| Low | deploy workflow does not run notebooks | Accepted, documented |
| Not verified | Actions execution, Pages publication | Documented |

## 8. Recommended before relying on the site

1. Push a branch and watch `validate-course.yml` once; fix whatever the runner disagrees with.
2. Enable Pages (Settings → Pages → GitHub Actions), then run `deploy-pages.yml` and open the URL.
3. Render the PlantUML diagrams into `docs/assets/diagrams/` in CI so site readers can see them.
4. Check one page at phone width; the table CSS is the only place a narrow layout can break.
