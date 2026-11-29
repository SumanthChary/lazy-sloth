#!/usr/bin/env python3
"""Build a self-contained zip of the game for itch.io (or any game portal).

itch.io runs HTML games inside its own frame on its own domain, so this build:
  - bundles three.js and the two fonts instead of loading them from CDNs
  - drops the Vercel analytics snippet and the old-address redirect
  - points share links at the main website
  - uses relative paths everywhere

Usage:  python3 scripts/build-itch.py
Output: dist/do-nothing-sloth-itch.zip  (upload this file to itch.io)
"""
import pathlib, shutil, subprocess, sys, tarfile, tempfile, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT_DIR = DIST / "itch"
ZIP = DIST / "do-nothing-sloth-itch.zip"
SITE = "https://do-nothing-sloth.vercel.app"
FONTS = {
    "Fredoka": ("@fontsource/fredoka", [500, 600, 700]),
    "Nunito": ("@fontsource/nunito", [600, 700, 800]),
}


def npm_unpack(spec, into):
    """Download an npm package tarball and unpack it; returns the package dir."""
    name = subprocess.run(["npm", "pack", spec, "--silent"], cwd=into, check=True,
                          capture_output=True, text=True).stdout.strip().splitlines()[-1]
    dest = into / name.replace(".tgz", "")
    with tarfile.open(into / name) as t:
        t.extractall(dest, filter="data") if hasattr(tarfile, "data_filter") else t.extractall(dest)
    return dest / "package"


def replace_once(html, old, new):
    if html.count(old) != 1:
        sys.exit(f"build-itch: expected exactly one match for: {old[:70]!r}")
    return html.replace(old, new)


def main():
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    (OUT_DIR / "fonts").mkdir(parents=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        three = npm_unpack("three@0.128.0", tmp)
        shutil.copy(three / "build" / "three.min.js", OUT_DIR / "three.min.js")
        shutil.copy(three / "LICENSE", OUT_DIR / "three-LICENSE.txt")
        css = []
        for family, (pkg, weights) in FONTS.items():
            src = npm_unpack(pkg, tmp)
            slug = family.lower()
            for w in weights:
                f = f"{slug}-latin-{w}-normal.woff2"
                shutil.copy(src / "files" / f, OUT_DIR / "fonts" / f)
                css.append(f"@font-face {{ font-family: \"{family}\"; font-style: normal; font-weight: {w}; "
                           f"font-display: swap; src: url(\"{f}\") format(\"woff2\"); }}")
            shutil.copy(src / "LICENSE", OUT_DIR / "fonts" / f"{slug}-OFL.txt")
        (OUT_DIR / "fonts" / "fonts.css").write_text("\n".join(css) + "\n")

    html = (ROOT / "index.html").read_text()
    html = replace_once(html, '''<script>
  /* the old address sends visitors to the main one, where analytics is on */
  if (location.hostname === "lazy-sloth.vercel.app") location.replace("https://do-nothing-sloth.vercel.app" + location.pathname + location.search + location.hash);
</script>
''', "")
    html = replace_once(html, '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@600;700;800&display=swap" rel="stylesheet">''',
                        '<link rel="stylesheet" href="fonts/fonts.css">')
    html = replace_once(html, '''<script>
  window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
</script>
<script defer src="/_vercel/insights/script.js"></script>
''', "")
    html = replace_once(html, '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>',
                        '<script src="three.min.js"></script>')
    html = replace_once(html, 'href="/favicon.svg"', 'href="favicon.svg"')
    html = replace_once(html, 'const SITE = /^https?:$/.test(location.protocol) ? location.origin : "https://do-nothing-sloth.vercel.app";',
                        f'const SITE = "{SITE}";')
    (OUT_DIR / "index.html").write_text(html)
    shutil.copy(ROOT / "favicon.svg", OUT_DIR / "favicon.svg")

    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT_DIR.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(OUT_DIR))
    print(f"built {ZIP.relative_to(ROOT)} ({ZIP.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
