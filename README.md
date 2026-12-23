# kettlespark.com — auto mirror of steam-studio.github.io

`.github/workflows/mirror.yml` is scheduled every 15 minutes (GitHub really runs it every 4-8 hours), and also runs on push / by hand:
it checks out the public repo `steam-studio/steam-studio.github.io`, runs `mirror.py`, and deploys
the result to GitHub Pages at **kettlespark.com**. Edit only the main site; this copy follows by itself.

`mirror.py` changes, on every page except privacy/terms:
- 3-ribbon S logo -> KettleSpark kettle-controller icon + ribbon-K wordmark (files in `brand/`)
- "STEAM Studio" -> "KettleSpark Studio" (+ note "Google Play: STEAM Studio")
- favicons, apple-touch-icon, logo-512, og.jpg -> KettleSpark versions

Kept unchanged on purpose: privacy/terms pages (legal developer name on Play is STEAM Studio),
app-ads.txt, versions.json, ai.json.

Since 22/12/2026 kettlespark.com is the address Google should index: the main site's build
(`BASE` in store/site_build/build.py) writes canonical, hreflang, og:url, JSON-LD and sitemap.xml
with https://kettlespark.com/. robots.txt, sitemap.xml, sitemap.txt and the google/naver
verification files are copied too.

GitHub often delays the 15-minute schedule by hours. Publish the main site with
`bash ~/workspace/G2026/store/site_build/publish.sh`: it pushes, starts this workflow and waits until both sites match.
Check by eye: https://kettlespark.com/version/ (`site-version.json` here also holds the source commit).

Local preview: `python3 mirror.py ../studio-site /tmp/ksm` then serve /tmp/ksm.
