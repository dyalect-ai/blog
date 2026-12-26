<div align="center">

<img src="docs/assets/banner.svg" width="100%" alt="Dyalect Research Blog">

[Local preview](#local-preview) &nbsp; / &nbsp; [Reference](#reference)

</div>

## Read the experiments behind our models.

[Browse the published articles](https://dyalect-ai.github.io/blog/) or preview the static site locally. The post index drives navigation, while each article keeps its own HTML and illustrations.

<p align="center"><strong>Article</strong> &nbsp; → &nbsp; <strong>Index</strong> &nbsp; → &nbsp; <strong>Static site</strong></p>

## Local preview

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Visit http://127.0.0.1:8000/ and follow a post from the index. After editing metadata, run `python3 build.py` and check the generated changes before publication.

## Explore

[Post index](posts.json) &nbsp; · &nbsp; [Site builder](build.py) &nbsp; · &nbsp; [PDF printer](make_pdf.py) &nbsp; · &nbsp; [Content license](LICENSE-CONTENT)

## Reference

<details>
<summary>Open the full Dyalect Research Blog guide</summary>

## Overview

The public research blog of Dyalect: what we learn while building specialized models, with the numbers behind every claim. A home page and a post index in plain static HTML and CSS, with no framework, no runtime dependency and no build step at serve time. GitHub Pages publishes the repository root of `main` as is.

## Highlights

| Area | Details |
| :--- | :--- |
| **7 posts** | Each one self-contained in `<slug>/`, exported by the project that produced it |
| **0 outside requests** | No font CDN, no analytics, no framework; everything a page loads comes from this repository |
| **1 source of truth** | `posts.json` drives the home page, the post index, the 404 page, the feed and the sitemap via `build.py` |
| **Signal style** | Orange, black, white and a warm grey; flat fills, 1px hairlines, corners of 4px at most |
| **Licences** | MIT for code, CC BY 4.0 for posts, SIL OFL 1.1 for Geist fonts |

## What this is

This repository *is* the blog — not an application that renders one. Every post is a
self-contained folder, `<slug>/`, exported by the project that produced it; the
home page, the post index, the 404 page, the feed and the sitemap are generated from
`posts.json` by `build.py`. Nothing comes from another server: no font CDN, no
analytics, no framework.

That constraint is deliberate. A post is one folder: an HTML file with its charts as
inline SVG, small inline scripts for the interactive figures, any pictures in `ex/`,
and its fonts subsetted alongside. It renders identically years later, offline, and
from any mirror.

The look follows the Signal design system: orange, black, white and a warm grey;
flat fills and 1px hairlines; corners of 4px at most; light display type with English
headlines in sentence case (capital first letter, full stop); mono for labels and data; one orange element per screen. The
tokens sit at the top of `assets/site.css`.

## Layout

| Path | Role |
|---|---|
| `build.py` | Generates `index.html`, `posts/index.html`, `404.html`, `feed.xml`, `sitemap.xml` and `robots.txt` from `posts.json`, and adds contents, figure links and metadata to each post. |
| `make_pdf.py` | Prints a post to `<slug>/paper.pdf` and closes the gaps that tall figures leave. |
| `posts.json` | Single source of truth for the index: `slug`, `title`, `date`, `tag`, `summary`; optional `updated`, `cover`, `cover_bg`, `search` (search-result text, under 160 characters), `search_title`, `next` (what to read next, with a reason). |
| `site.json` | Blog name and canonical base URL, used for absolute `og:` tags. |
| `<slug>/` | One post, self-contained — see below. Served at `/blog/<slug>/`. |
| `posts/` | Generated: the index listing every post. |
| `assets/` | Shared stylesheet, Geist fonts (SIL OFL 1.1), avatar, site share card `og.jpg`. |
| `.nojekyll` | Tells Pages to publish the build untouched. |

Generated pages are committed, so Pages needs no CI step to deploy. Edit the
generator and the data, never the generated HTML.

## Post anatomy

| File | Purpose |
|---|---|
| `index.html` | The post itself: prose, charts as inline SVG, styles and scripts scoped to the page. |
| `paper.pdf` | The same post for print, made by `make_pdf.py`. |
| `ex/` | Optional: pictures the figures use, loaded when a figure comes near the screen. |
| `og.jpg` | 1200×630 share card for link previews. |
| `cover.jpg` | Optional 1200×630 index thumbnail: the post's signature figure, no title. Falls back to `og.jpg`. |
| `fonts/` | Subsetted Geist, referenced relatively; `OFL.txt` travels with them. |

## Writing a post

```bash
# 1. export the post into <slug>/       (index.html, og.jpg, cover.jpg, fonts/)
# 2. add its entry to posts.json        (slug, title, date, tag, summary)
python3 build.py
python3 make_pdf.py <slug>              # needs Google Chrome, pymupdf, numpy, websocket-client
git status                              # stage by name: the post, posts.json and the generated pages
git add <slug> posts.json index.html posts/index.html 404.html feed.xml sitemap.xml
git commit -m "Add post: <slug>" && git push
```

`build.py` stops if a slug in `posts.json` has no `<slug>/index.html`, or if a post uses
one id twice, which would send a contents link to the wrong place.

The date is rendered as `Nov 7, 2026`; the summary is the line shown under the title
on the index and in link previews.

## Local preview

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open <http://127.0.0.1:8000/>. Everything is static; no install step, no watcher.

## Publishing

GitHub Pages, source `main` / root, rebuilt on every push to `main`. The absolute URLs
in `og:url` and `og:image` come from `base` in `site.json` — if the blog moves to
another host, update that value and rebuild, or link previews will point at the wrong
domain.

## License

| What | License | Terms |
|---|---|---|
| Code: `build.py`, `make_pdf.py`, `assets/site.css` | MIT | [`LICENSE`](LICENSE) |
| Posts, copy, images | CC BY 4.0 | [`LICENSE-CONTENT`](LICENSE-CONTENT) |
| Geist fonts | SIL OFL 1.1 | `OFL.txt` in each `fonts/` directory |

</details>

---

[LICENSE](LICENSE) · [LICENSE-CONTENT](LICENSE-CONTENT)
