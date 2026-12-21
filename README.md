# kettlespark.com — auto mirror of steam-studio.github.io

`.github/workflows/mirror.yml` runs every 15 minutes (and on push / by hand):
it checks out the public repo `steam-studio/steam-studio.github.io`, runs `mirror.py`, and deploys
the result to GitHub Pages at **kettlespark.com**. Edit only the main site; this copy follows by itself.

`mirror.py` changes, on every page except privacy/terms:
- 3-ribbon S logo -> KettleSpark kettle-controller icon + ribbon-K wordmark (files in `brand/`)
- "STEAM Studio" -> "KettleSpark Studio" (+ note "Google Play: STEAM Studio")
- favicons, apple-touch-icon, logo-512, og.jpg -> KettleSpark versions

Kept unchanged on purpose: privacy/terms pages (legal developer name on Play is STEAM Studio),
app-ads.txt, versions.json, ai.json, and canonical/hreflang/og:url (they point at
steam-studio.github.io so Google treats this copy as a duplicate, no SEO split).
When the studio really renames, flip the canonical in the main site instead.

Local preview: `python3 mirror.py ../studio-site /tmp/ksm` then serve /tmp/ksm.
