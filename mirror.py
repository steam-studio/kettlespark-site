#!/usr/bin/env python3
"""Mirror steam-studio.github.io into a KettleSpark-branded copy for kettlespark.com.

Usage: python3 mirror.py <steam-studio site dir> <out dir>
- Copies every file; swaps the logo, favicons and og image, renames "STEAM Studio" to
  "KettleSpark Studio" in pages.
- site-version.json also gets the source commit and the mirror time.
- Privacy/terms pages, app-ads.txt, versions.json, ai.json are copied UNCHANGED
  (on Google Play the developer is still STEAM Studio).
- Since 22/12/2026 the site build writes canonical / hreflang / og:url / sitemap with
  https://kettlespark.com/, so this copy is the one Google should index. They are copied as they are.
"""
import json, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
HERE = Path(__file__).resolve().parent
BR = HERE / "brand"
SKIP = {".git", ".github", ".claude", "CNAME", ".nojekyll", ".DS_Store"}

# KettleSpark icon (kettle-shaped controller). Body/handle use --mk-i so the dark footer can recolour it.
ICON = ('<svg class="mark ks" viewBox="-8 40 238 180" aria-hidden="true">'
        '<path d="M90 112C86 66 154 66 150 112" fill="none" stroke="var(--mk-i,#302859)" stroke-width="13" stroke-linecap="round"/>'
        '<path d="M44 150L12 118L22 108L56 132Z" fill="var(--mk-i,#302859)" stroke="var(--mk-i,#302859)" stroke-width="8" stroke-linejoin="round"/>'
        '<path d="M72 106H168C194 106 208 124 212 148L218 186C220 204 206 214 192 208C181 203 175 195 165 187H75C65 195 59 203 48 208C34 214 20 204 22 186L28 148C32 124 46 106 72 106Z" fill="var(--mk-i,#302859)"/>'
        '<path d="M100 106C104 91 136 91 140 106Z" fill="var(--mk-i,#302859)"/><circle cx="120" cy="92" r="6" fill="#fdb827"/>'
        '<rect x="62" y="141" width="38" height="13" rx="3" fill="var(--mk-d,#f6ead4)"/><rect x="74.5" y="128.5" width="13" height="38" rx="3" fill="var(--mk-d,#f6ead4)"/>'
        '<circle cx="155" cy="139" r="10" fill="#fb664c"/><circle cx="176" cy="159" r="10" fill="#fdb827"/>'
        '<path d="M170 4C192 24 190 52 166 68C151 78 139 88 135 106C112 94 103 70 115 53C128 36 162 30 170 4Z" fill="#fdb827" transform="translate(-50,57) scale(0.5)"/>'
        '<path d="M60 46Q62.2 57 73 59.2Q62.2 61.4 60 72.4Q57.8 61.4 47 59.2Q57.8 57 60 46Z" fill="#fb664c"/></svg>')
K = ('<svg class="ksk" viewBox="38 58 192 214" aria-hidden="true"><g stroke-linejoin="round">'
     '<path d="M128 180L158 160L224 248L184 266Z" fill="#fdb827" stroke="#fdb827" stroke-width="7"/>'
     '<path d="M42 84L94 64L94 248L42 268Z" fill="var(--mk-i,#302859)" stroke="var(--mk-i,#302859)" stroke-width="7"/>'
     '<path d="M94 144C138 128 178 102 200 62L224 78C200 132 152 172 94 200Z" fill="#fb664c" stroke="#fb664c" stroke-width="7"/></g></svg>')
SEAL_K = ('<svg x="66" y="64" width="68" height="74" viewBox="38 58 192 214"><g stroke-linejoin="round" fill="#f6ead4" stroke="#f6ead4" stroke-width="7">'
          '<path d="M128 180L158 160L224 248L184 266Z" opacity=".8"/><path d="M42 84L94 64L94 248L42 268Z"/>'
          '<path d="M94 144C138 128 178 102 200 62L224 78C200 132 152 172 94 200Z"/></g></svg>')
CSS = ('<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&display=swap" rel="stylesheet">'
       '<style>.brand .mark.ks{width:54px;height:41px;transform:translateY(-1px)}'
       '.brand-tx b.ksw{font-family:"Bricolage Grotesque",var(--serif);font-weight:800;letter-spacing:-.02em;display:inline-flex;align-items:baseline;white-space:nowrap}'
       '.ksk{display:inline-block;width:.86em;height:.92em;margin-right:-.04em;align-self:flex-end;transform:translateY(.05em) scale(.96);transform-origin:bottom left}'
       '.ftr .mark{--mk-d:#302859}.ftr .ksk{--mk-i:#f6ead4}'
       '.ks-note{opacity:.75;font-size:.85em}'
       '@media (max-width:560px){.brand .mark.ks{width:44px;height:33px}}</style>')

MARK_RE = re.compile(r'<svg class="mark" viewBox="-14 -10 296 472"[^>]*>.*?</svg>', re.S)
SEAL_MARK_RE = re.compile(r'<svg x="76" y="58" width="48" height="78" viewBox="-14 -10 296 472"[^>]*>.*?</svg>', re.S)
URL_ATTR = re.compile(r'(<link[^>]+rel="(?:canonical|alternate)"[^>]*>|<meta[^>]+property="og:url"[^>]*>)')

def legal(rel: Path) -> bool:
    return any(p in ("privacy", "terms") for p in rel.parts)

def brand_html(t: str) -> str:
    t = MARK_RE.sub(ICON, t)
    t = SEAL_MARK_RE.sub(SEAL_K, t)
    t = t.replace("<b>STEAM</b><i>STUDIO</i>", f'<b class="ksw">{K}ettleSpark</b><i>STUDIO</i>')
    t = t.replace("STEAM STUDIO • ORIGINAL GAMES • HANDCRAFTED •", "KETTLESPARK • ORIGINAL GAMES • HANDCRAFTED • ")
    t = t.replace("<dd>STEAM Studio</dd>", '<dd>KettleSpark Studio <span class="ks-note">(Google Play: STEAM Studio)</span></dd>')
    # keep URLs in canonical/hreflang/og:url untouched, rename the brand everywhere else
    keep = {}
    def hold(m):
        keep[f"\0{len(keep)}\0"] = m.group(0); return f"\0{len(keep)-1}\0"
    t = URL_ATTR.sub(hold, t)
    t = t.replace("STEAM Studio", "KettleSpark Studio")
    # tell Google both names are one studio (Play still shows STEAM Studio)
    t = re.sub(r'("@type": ?"Organization", ?"name": ?"KettleSpark Studio")', r'\1, "alternateName": "STEAM Studio"', t)
    for k, v in keep.items(): t = t.replace(k, v)
    t = t.replace("</head>", CSS + "</head>", 1)
    if "Google Play: STEAM Studio" not in t:  # footer note so the Play developer name is never a surprise
        t = re.sub(r"(© \d{4} KettleSpark Studio\.)", r'\1 <span class="ks-note">Google Play: STEAM Studio.</span>', t, count=1)
    return t

if OUT.exists(): shutil.rmtree(OUT)
n_html = n_legal = 0
for f in SRC.rglob("*"):
    rel = f.relative_to(SRC)
    if rel.parts[0] in SKIP or f.name in SKIP:
        continue
    d = OUT / rel
    if f.is_dir(): d.mkdir(parents=True, exist_ok=True); continue
    d.parent.mkdir(parents=True, exist_ok=True)
    if f.suffix == ".html" and not legal(rel):
        d.write_text(brand_html(f.read_text(encoding="utf-8")), encoding="utf-8"); n_html += 1
    else:
        shutil.copy2(f, d); n_legal += f.suffix == ".html"

A = OUT / "assets"
for src, dst in (("ks-favicon.svg", "favicon.svg"), ("favicon-32.png", "favicon-32.png"),
                 ("favicon-180.png", "apple-touch-icon.png"), ("favicon-512.png", "logo-512.png"), ("og.jpg", "og.jpg")):
    shutil.copy2(BR / src, A / dst)
# which source commit this copy was made from: /version/ and publish.sh compare it with the main site
ver = json.loads((SRC / "site-version.json").read_text()) if (SRC / "site-version.json").exists() else {}
ver["source"] = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
ver["mirrored"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
(OUT / "site-version.json").write_text(json.dumps(ver) + "\n")
(OUT / "CNAME").write_text("kettlespark.com\n")
(OUT / ".nojekyll").write_text("")
print(f"mirrored: {n_html} branded pages, {n_legal} legal pages unchanged -> {OUT}")
