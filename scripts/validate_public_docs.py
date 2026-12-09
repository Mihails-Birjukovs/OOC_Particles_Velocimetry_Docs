#!/usr/bin/env python3
"""Fail-closed validation of publicly publishable OOC documentation only.

Do not turn this into a recursive copy from the private source repository.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
EXPECTED = {
    "index.md",
    "getting-started/index.md",
    "tutorials/first-run.md",
    "methods/index.md",
    "examples/index.md",
    "validation/index.md",
    "licensing/index.md",
    "reference/USAGE.md",
    "reference/METHODS.md",
    "reference/parameters.md",
    "reference/wolfram-examples.md",
    "pipeline/index.md",
    "assets/pipeline-v5.2.svg",
    "assets/inm-horizontal.svg",
    "assets/inm-mark.svg",
    "assets/inm-square-footer.svg",
    "stylesheets/inm.css",
    "javascripts/mathjax.js",
    "credits/index.md",
    "research/index.md",
    "assets/real-run1-historical-v5.svg",
    "tutorials/synthetic-sequence.md",
    "tutorials/real-run1.md",
    "development/index.md",
    "assets/development-roadmap.svg",
}
BLOCKED_EXTENSIONS = {".nb", ".wl", ".7z", ".tif", ".tiff", ".csv", ".pdf", ".edoc"}
BLOCKED_PATHS = (r"D:\\\\BIG DATA", r"/mnt/data/", r"/home/oai/")


def main() -> None:
    actual = {p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*") if p.is_file()}
    if actual != EXPECTED:
        raise SystemExit(f"Unexpected/missing public documentation files: {sorted(actual ^ EXPECTED)}")
    for name in actual:
        p = DOCS / name
        if p.suffix.lower() in BLOCKED_EXTENSIONS:
            raise SystemExit(f"Disallowed public artifact: {name}")
        data = p.read_text(encoding="utf-8")
        for private_fragment in BLOCKED_PATHS:
            if private_fragment in data:
                raise SystemExit(f"Unreviewed internal path in public page: {name}")
        if re.search(r"(?i)(?:password|api[_-]?key|secret)[ \t]*[:=][ \t]*[\w-]{8,}", data):
            raise SystemExit(f"Possible credentials in public page: {name}")
    # One specifically authorized low-resolution historical-v5 montage.
    montage = (DOCS / "assets/real-run1-historical-v5.svg").read_text(encoding="utf-8")
    if (len(montage) > 140_000 or
        montage.count("data:image/jpeg;base64,") != 4 or
        "<script" in montage.lower() or
        "This is NOT a v5.2" not in montage):
        raise SystemExit("Invalid publication-approved Run 1 montage")
    for logo_path in ("assets/inm-horizontal.svg", "assets/inm-mark.svg", "assets/inm-square-footer.svg"):
        logo = (DOCS / logo_path).read_text(encoding="utf-8")
        if ('viewBox=' not in logo or 'fill="#004b8e"' not in logo
            or 'fill="#f47b20"' not in logo or '<script' in logo.lower()):
            raise SystemExit("Unexpected INM brand asset: " + logo_path)
    # Copyright / generator link styles must override Zensical's dark defaults.
    css = (DOCS / "stylesheets/inm.css").read_text(encoding="utf-8")
    for fragment in (
        "footer.md-footer .md-footer-meta .md-copyright",
        ".md-copyright a:visited",
        "color: #ffffff !important;",
    ):
        if fragment not in css:
            raise SystemExit("Missing Zensical copyright contrast fix: " + fragment)
    config = (ROOT / "zensical.toml").read_text(encoding="utf-8")
    mathjs = (DOCS / "javascripts/mathjax.js").read_text(encoding="utf-8")
    if not all(x in config for x in ("pymdownx.arithmatex.generic = true", "javascripts/mathjax.js", "mathjax@3.2.2")) or 'tags: "all"' not in mathjs or "document$.subscribe" not in mathjs:
        raise SystemExit("Required numbered MathJax configuration missing")
    config = (ROOT / "zensical.toml").read_text(encoding="utf-8")
    if 'repo_url = "https://github.com/Mihails-Birjukovs/OOC_Particles_Velocimetry_Docs"' not in config:
        raise SystemExit("GitHub icon must link to reviewed public docs repository")
    print(f"Public documentation allowlist verified: {len(actual)} curated files")


if __name__ == "__main__":
    main()
