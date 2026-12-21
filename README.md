<div align="center">

<img src="docs/assets/banner.svg" width="100%" alt="Dyalect Research Blog">

**English** · [简体中文](README.zh-CN.md) &nbsp; / &nbsp; [Local preview](#local-preview) &nbsp; / &nbsp; [Reference](#reference)

</div>

## Read the experiments behind our models.

[Browse the published articles](https://dyalect-ai.github.io/blog/) or preview the static site locally. The post index drives navigation, while each article keeps its own HTML and illustrations.

<p align="center"><strong>Article</strong> &nbsp; → &nbsp; <strong>Index</strong> &nbsp; → &nbsp; <strong>Static site</strong></p>

## Local preview

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Visit http://127.0.0.1:8000/ and follow a post from the index. After editing metadata, run python3 build.py and check the generated changes before publication.

## Explore

[Post index](posts.json) &nbsp; · &nbsp; [Site builder](build.py) &nbsp; · &nbsp; [Content license](LICENSE-CONTENT)

## Reference

<details>
<summary>Open the full Dyalect Research Blog guide</summary>

## Overview

The public research blog of Dyalect: what we learn while building specialized models, with the numbers behind every claim. A home page and a post index in plain static HTML and CSS, with no framework, no runtime dependency and no build step at serve time. GitHub Pages publishes the repository root of `main` as is.

## Highlights

| Area | Details |
| :--- | :--- |
| **6 posts** | Each one self-contained in `<slug>/`, exported by the project that produced it |
| **0 runtime fetches** | No font CDN, no analytics, no JavaScript bundle, no hydration step |
| **1 source of truth** | `posts.json` generates the home page, the post index and the 404 page via `build.py` |
| **Signal style** | Orange, black, white and a warm grey; flat fills, 1px hairlines, corners of 4px at most |
| **Licences** | MIT for code, CC BY 4.0 for posts, SIL OFL 1.1 for Geist fonts |

## What this is

This repository *is* the blog — not an application that renders one. Every post is a
self-contained folder, `<slug>/`, exported by the project that produced it; the
home page, the post index and the 404 page are generated from `posts.json` by
`build.py`. Nothing is fetched at runtime: no font CDN, no analytics, no JavaScript
bundle, no hydration step.

That constraint is deliberate. A post is a single HTML file with its figures inlined
as SVG and its fonts subsetted alongside it, so it renders identically years later,
offline, and from any mirror.

The look follows the Signal design system: orange, black, white and a warm grey;
flat fills and 1px hairlines; corners of 4px at most; light display type with English
headlines in sentence case (capital first letter, full stop); mono for labels and data; one orange element per screen. The
tokens sit at the top of `assets/site.css`.

## Layout

| Path | Role |
|---|---|
| `build.py` | Generates `index.html`, `posts/index.html` and `404.html` from `posts.json`. |
| `posts.json` | Single source of truth for the index: `slug`, `title`, `date`, `tag`, `summary`. |
| `site.json` | Blog name and canonical base URL, used for absolute `og:` tags. |
| `<slug>/` | One post, self-contained — see below. Served at `/<slug>/`. |
| `posts/` | Generated: the index listing every post. |
| `assets/` | Shared stylesheet, Geist fonts (SIL OFL 1.1), avatar, site share card `og.jpg`. |
| `.nojekyll` | Tells Pages to publish the build untouched. |

Generated pages are committed, so Pages needs no CI step to deploy. Edit the
generator and the data, never the generated HTML.

## Post anatomy

| File | Purpose |
|---|---|
| `index.html` | The post itself: prose, figures as inline SVG, styles scoped to the page. |
| `og.jpg` | 1200×630 share card for link previews. |
| `cover.jpg` | Optional 1200×630 index thumbnail: the post's signature figure, no title. Falls back to `og.jpg`. |
| `fonts/` | Subsetted Geist, referenced relatively; `OFL.txt` travels with them. |

## Writing a post

```bash
# 1. export the post into <slug>/       (index.html, og.jpg, fonts/)
# 2. add its entry to posts.json        (slug, title, date, tag, summary)
python build.py
git add -A && git commit -m "Add post: <slug>" && git push
```

`build.py` asserts that every slug in `posts.json` has a matching
`<slug>/index.html`, so a missing export fails before any file is written.

The date is rendered as `Nov 7, 2026`; the summary is the line shown under the title
on the index and in link previews.

## Local preview

```bash
python3 -m http.server -d . 8000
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
| Code — `build.py`, `assets/site.css` | MIT | [`LICENSE`](LICENSE) |
| Posts, copy, images | CC BY 4.0 | [`LICENSE-CONTENT`](LICENSE-CONTENT) |
| Geist fonts | SIL OFL 1.1 | `OFL.txt` in each `fonts/` directory |

</details>

---

[LICENSE](LICENSE) · [LICENSE-CONTENT](LICENSE-CONTENT)
