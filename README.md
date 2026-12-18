# Eric Baković — personal site

This is a static rebuild of the Google Sites page, built for GitHub Pages.

## Local preview

Open `index.html` directly in a browser, or run any static file server from this folder if you prefer.

## Publishing to GitHub Pages

1. Create a new GitHub repository, for example `ebakovic.github.io` if this should be your main site at `https://ebakovic.github.io`, or any other repo name for a project site.
2. Push this folder to that repository.
3. In the repository settings, enable GitHub Pages and choose the `main` branch / root folder.

The `.nojekyll` file tells GitHub Pages to serve the site exactly as committed.

## Works page

The Works page is generated from `data/works.json`. The individual BibTeX files live in `bibtex/`, and the combined file is `bibtex/works.bib`.

The `academicpages/` folder contains an alternate static version styled after the old AcademicPages template.

Individual BibTeX filenames use their citation keys; `bibtex/keys.json` maps each `works.json` entry to its BibTeX key.

To rebuild them from an exported Google Docs HTML file:

```sh
python3 scripts/parse_works.py /path/to/works.html data/works.json
python3 scripts/build_bibtex.py data/works.json bibtex
```
