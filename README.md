# ZKNOX Blog

Source of the ZKNOX blog, published at <https://zknox.eth.limo>.

Posts are written in Markdown and turned into a static site by a single
script, `publish.py`, which wraps each post with the ZKNOX header and footer,
builds the index and category pages, and generates an RSS feed.

## Quick start: test locally

```bash
python3 publish.py posts/*.md && python3 -m http.server 8000 -d site
```

Then open <http://localhost:8000>. Rerun the command after editing a post.

## Requirements

- Python 3 (standard library only)
- [pandoc](https://pandoc.org/) (Markdown to HTML)
- rsync (copies images at build time, and deploys)

## Writing a post

Create `posts/<slug>.md`. The file must start with a metadata block, one
item per line, before any content:

```markdown
[category]: <> (Privacy, Post-quantum)
[date]: <> (2026/11/05)
[title]: <> (Analysis of the quantum threat on the privacy of Kohaku protocols)

First paragraph of the post...
```

- `category`: one or more categories, comma separated. Each category gets
  its own listing page under `categories/`.
- `date`: `YYYY/MM/DD`. It sets the post's URL,
  `posts/YYYY/MM/DD/<slug>.html`, and the order on the index page.
- `title`: shown as the page heading, the browser title and the RSS entry.
- `pandoc` (optional): extra pandoc flags for this post only.

Images go in `images/` and are referenced relative to the post's output
location, which is four directories below the site root:

```markdown
![caption](../../../../images/my-figure.png)
```

LaTeX math (`$...$` and `$$...$$`) is rendered by MathJax. Code blocks are
syntax highlighted by pandoc.

Work in progress can live in `draft/`; it is not built.

## Building and previewing

From the repository root:

```bash
python3 publish.py posts/*.md        # builds the site into site/
python3 -m http.server 8000 -d site  # serves it
```

Then open <http://localhost:8000>. There is no watch mode: rerun the first
command after each edit. Passing a single file (`python3 publish.py
posts/my-post.md`) rebuilds only that post, but the index, category pages
and feed are always regenerated.

Serve the site over HTTP rather than opening the files directly: some
browsers block the MathJax script from `file://` URLs.

`site/` is generated and ignored by git.

## Publishing

```bash
python3 publish.py --sync
```

This rsyncs `site/` to the server and path set in `config.md`. Build first:
`--sync` only uploads what is already in `site/`.

## Layout

```
posts/                 Markdown sources, one file per post
draft/                 Posts not yet published (not built)
images/                Figures and logos referenced by posts
css/                   Theme stylesheets (copied into site/)
scripts/tex-svg.js     MathJax bundle (copied into site/)
scripts/bench-nonnative/  Go benchmark accompanying the BN254 migration post
publish.py             Build script: templates, header, footer, index, RSS
config.md              Site title, posts directory, deploy server and path
download_and_replace.py  Helper: downloads remote images of a post into
                       images/<dir> and rewrites the links to local paths
site/                  Build output (ignored by git)
```

## Header and footer

The navigation bar and footer are defined as templates in `publish.py`.
They mirror the ones of the ZKNOX website
(<https://github.com/ZKNoxHQ/website>, `nav.js` and `styles.css`). When the
website's navigation changes, update the templates here to match.

## Importing a post from HackMD

Export the note as Markdown, add the metadata block, then run

```bash
python3 download_and_replace.py posts/<slug>.md images/<slug> <slug>
```

to download its remote images into `images/<slug>/` and point the links at
the local copies.
