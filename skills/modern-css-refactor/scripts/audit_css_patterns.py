#!/usr/bin/env python3
"""Scan a project for legacy CSS patterns with modern native replacements."""

from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


CSS_EXTENSIONS = {".css", ".scss", ".sass", ".less", ".pcss", ".postcss"}
MARKUP_EXTENSIONS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}
SCRIPT_EXTENSIONS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte"}
DEFAULT_EXTENSIONS = CSS_EXTENSIONS | MARKUP_EXTENSIONS | SCRIPT_EXTENSIONS

IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "bower_components",
    "vendor",
    "dist",
    "build",
    "coverage",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".astro",
    "out",
    "public/build",
}


@dataclass(frozen=True)
class Pattern:
    id: str
    category: str
    risk: str
    extensions: set[str]
    regex: re.Pattern[str]
    suggestion: str


def rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.IGNORECASE | re.MULTILINE | re.DOTALL)


PATTERNS = [
    Pattern(
        "absolute-transform-centering",
        "layout",
        "manual",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"position\s*:\s*absolute\b[\s\S]{0,700}transform\s*:\s*translate\(\s*-50%\s*,\s*-50%\s*\)"),
        "Consider grid/flex centering with place-items or justify/align when absolute positioning is only used for centering.",
    ),
    Pattern(
        "padding-aspect-ratio-hack",
        "layout",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"padding-(top|bottom)\s*:\s*(56\.25|75|66\.666|62\.5|[0-9.]+)%"),
        "Replace intrinsic-ratio padding wrappers with aspect-ratio when the wrapper is only preserving media shape.",
    ),
    Pattern(
        "spacing-margin-cleanup",
        "layout",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"(:not\(\s*:last-child\s*\)|:last-child|:first-child|\*\s*\+\s*\*)[\s\S]{0,180}\bmargin-(top|right|bottom|left|inline|block)\s*:"),
        "Review child margin spacing; flex/grid gap is usually simpler and removes last-child overrides.",
    ),
    Pattern(
        "physical-direction-property",
        "layout",
        "progressive",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"\b(margin|padding|border)-(left|right)\b|(^|[;{\s])(left|right)\s*:"),
        "Consider logical properties for direction-aware layout, especially in shared components.",
    ),
    Pattern(
        "four-offset-overlay",
        "layout",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"top\s*:\s*0\s*;?[\s\S]{0,240}right\s*:\s*0\s*;?[\s\S]{0,240}bottom\s*:\s*0\s*;?[\s\S]{0,240}left\s*:\s*0\s*;?"),
        "Use inset: 0 for full overlays when all four offsets are equal.",
    ),
    Pattern(
        "mobile-100vh",
        "layout",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"\b(min-height|height|max-height)\s*:\s*100vh\b"),
        "For mobile panels, add a dynamic viewport unit fallback pair such as min-height: 100vh; min-height: 100dvh.",
    ),
    Pattern(
        "float-or-clearfix-layout",
        "layout",
        "manual",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"\bfloat\s*:\s*(left|right)\b|\bclearfix\b|clear\s*:\s*both\b"),
        "Review float or clearfix layout for replacement with flex, grid, or flow-root when it is not text wrap.",
    ),
    Pattern(
        "background-image-cover",
        "layout",
        "manual",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"background-image\s*:[\s\S]{0,260}background-size\s*:\s*cover"),
        "If the image is content rather than decoration, prefer img/picture with object-fit: cover.",
    ),
    Pattern(
        "media-query-breakpoint",
        "layout",
        "progressive",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"@media\s*\([^)]*(min-width|max-width|width\s*[<>=])"),
        "For reusable components, consider container queries instead of viewport-only breakpoints.",
    ),
    Pattern(
        "manual-heading-breaks",
        "typography",
        "safe",
        MARKUP_EXTENSIONS,
        rx(r"<br\s*/?>"),
        "If this break controls headline wrapping, consider text-wrap: balance and remove manual line breaks.",
    ),
    Pattern(
        "fluid-type-breakpoints",
        "typography",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"@media[\s\S]{0,260}font-size\s*:"),
        "Repeated responsive font-size rules may be replaceable with clamp() fluid type.",
    ),
    Pattern(
        "legacy-line-clamp",
        "typography",
        "progressive",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"-webkit-line-clamp|-webkit-box-orient"),
        "Review whether modern line-clamp can replace the older WebKit box pattern for target browsers.",
    ),
    Pattern(
        "font-face-without-display",
        "typography",
        "safe",
        CSS_EXTENSIONS,
        rx(r"@font-face\s*{(?:(?!font-display).)*?}"),
        "Consider font-display to avoid invisible text, unless the product intentionally blocks rendering for this font.",
    ),
    Pattern(
        "sass-color-function",
        "color",
        "progressive",
        {".scss", ".sass"},
        rx(r"\b(lighten|darken|mix|transparentize|opacify|adjust-color|scale-color)\s*\("),
        "Consider color-mix(), relative color syntax, or OKLCH tokens when runtime color derivation is useful.",
    ),
    Pattern(
        "custom-control-rebuild",
        "color",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"appearance\s*:\s*none[\s\S]{0,400}(checkbox|radio|input\[type=['\"]?(checkbox|radio|range))"),
        "If the custom control only changes tint, replace the rebuild with accent-color.",
    ),
    Pattern(
        "webkit-scrollbar",
        "color",
        "progressive",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"::\-webkit\-scrollbar"),
        "Prefer standard scrollbar-color and scrollbar-width, with vendor styling only as fallback if needed.",
    ),
    Pattern(
        "focus-without-focus-visible",
        "selectors",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r":focus(?![-\w])"),
        "Use :focus-visible for keyboard-focused affordances while preserving accessible focus indication.",
    ),
    Pattern(
        "outline-removed",
        "selectors",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"outline\s*:\s*(0|none)\b"),
        "Do not remove outlines without an equivalent :focus-visible style.",
    ),
    Pattern(
        "important-specificity",
        "selectors",
        "manual",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"!important"),
        "Investigate whether :where(), selector simplification, tokens, or @layer can remove specificity escalation.",
    ),
    Pattern(
        "modernizr-feature-class",
        "selectors",
        "progressive",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS | SCRIPT_EXTENSIONS,
        rx(r"\b(no-js|modernizr|cssanimations|flexbox|webp|no-webp)\b"),
        "Replace style-only feature classes with @supports when JavaScript detection is not needed.",
    ),
    Pattern(
        "js-scroll-listener",
        "animation",
        "manual",
        SCRIPT_EXTENSIONS,
        rx(r"addEventListener\s*\(\s*['\"]scroll['\"]"),
        "If the listener only drives visual state, review CSS sticky, scroll snap, scroll-state queries, or scroll-driven animations.",
    ),
    Pattern(
        "intersection-observer-visual-only",
        "animation",
        "manual",
        SCRIPT_EXTENSIONS,
        rx(r"new\s+IntersectionObserver\b"),
        "If the observer only triggers lazy rendering or decorative animation, consider content-visibility or scroll-driven CSS.",
    ),
    Pattern(
        "nth-child-animation-stagger",
        "animation",
        "progressive",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r":nth-child\([^)]+\)[\s\S]{0,180}(animation-delay|transition-delay)\s*:"),
        "Review hardcoded stagger ladders; custom properties or newer sibling-index() may be simpler.",
    ),
    Pattern(
        "prefers-reduced-motion-missing",
        "animation",
        "safe",
        CSS_EXTENSIONS | MARKUP_EXTENSIONS,
        rx(r"\b(animation|transition)\s*:"),
        "Verify non-trivial motion has a prefers-reduced-motion override.",
    ),
    Pattern(
        "sass-variables",
        "workflow",
        "manual",
        {".scss", ".sass"},
        rx(r"(^|[;{\s])\$[a-z0-9_-]+\s*:"),
        "For theme values that must change at runtime, consider CSS custom properties instead of Sass variables.",
    ),
    Pattern(
        "class-state-toggle",
        "workflow",
        "manual",
        SCRIPT_EXTENSIONS,
        rx(r"classList\.(add|remove|toggle)\s*\("),
        "If class toggles only encode style state, review whether :has(), popover, details, dialog, or CSS state selectors can own it.",
    ),
]


DEFAULT_SOURCE = "https://modern-css.com/#all-comparisons"

PATTERN_METADATA = {
    "absolute-transform-centering": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/centering-elements-without-the-transform-hack/",
        "confidence": 0.55,
        "autofix": "no",
    },
    "padding-aspect-ratio-hack": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/aspect-ratios-without-the-padding-hack/",
        "confidence": 0.86,
        "autofix": "candidate",
    },
    "spacing-margin-cleanup": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/spacing-elements-without-margin-hacks/",
        "confidence": 0.72,
        "autofix": "candidate",
    },
    "physical-direction-property": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/direction-aware-layouts-without-left-and-right/",
        "confidence": 0.58,
        "autofix": "no",
    },
    "four-offset-overlay": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/positioning-shorthand-without-four-properties/",
        "confidence": 0.9,
        "autofix": "candidate",
    },
    "mobile-100vh": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/mobile-viewport-height-without-100vh-hack/",
        "confidence": 0.8,
        "autofix": "candidate",
    },
    "float-or-clearfix-layout": {
        "support": "baseline-wide",
        "source": DEFAULT_SOURCE,
        "confidence": 0.56,
        "autofix": "no",
    },
    "background-image-cover": {
        "support": "behavior",
        "source": "https://modern-css.com/responsive-images-without-background-image-hack/",
        "confidence": 0.5,
        "autofix": "no",
    },
    "media-query-breakpoint": {
        "support": "baseline-new",
        "source": "https://modern-css.com/responsive-components-without-media-queries/",
        "confidence": 0.55,
        "autofix": "no",
    },
    "manual-heading-breaks": {
        "support": "baseline-new",
        "source": "https://modern-css.com/balanced-headlines-without-manual-line-breaks/",
        "confidence": 0.44,
        "autofix": "no",
    },
    "fluid-type-breakpoints": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/fluid-typography-without-media-queries/",
        "confidence": 0.64,
        "autofix": "no",
    },
    "legacy-line-clamp": {
        "support": "baseline-new",
        "source": "https://modern-css.com/multiline-text-truncation-without-javascript/",
        "confidence": 0.62,
        "autofix": "no",
    },
    "font-face-without-display": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/font-loading-without-invisible-text/",
        "confidence": 0.78,
        "autofix": "candidate",
    },
    "sass-color-function": {
        "support": "baseline-new",
        "source": "https://modern-css.com/color-variants-without-sass-functions/",
        "confidence": 0.6,
        "autofix": "no",
    },
    "custom-control-rebuild": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/styling-form-controls-without-rebuilding-them/",
        "confidence": 0.54,
        "autofix": "no",
    },
    "webkit-scrollbar": {
        "support": "baseline-new",
        "source": "https://modern-css.com/scrollbar-styling-without-webkit-pseudo-elements/",
        "confidence": 0.66,
        "autofix": "no",
    },
    "focus-without-focus-visible": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/focus-styles-without-annoying-mouse-users/",
        "confidence": 0.68,
        "autofix": "no",
    },
    "outline-removed": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/focus-styles-without-annoying-mouse-users/",
        "confidence": 0.74,
        "autofix": "no",
    },
    "important-specificity": {
        "support": "baseline-new",
        "source": "https://modern-css.com/controlling-specificity-without-important/",
        "confidence": 0.56,
        "autofix": "no",
    },
    "modernizr-feature-class": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/css-feature-detection-without-javascript/",
        "confidence": 0.58,
        "autofix": "no",
    },
    "js-scroll-listener": {
        "support": "limited",
        "source": "https://modern-css.com/scroll-linked-animations-without-a-library/",
        "confidence": 0.42,
        "autofix": "no",
    },
    "intersection-observer-visual-only": {
        "support": "limited",
        "source": "https://modern-css.com/lazy-rendering-without-intersection-observer/",
        "confidence": 0.44,
        "autofix": "no",
    },
    "nth-child-animation-stagger": {
        "support": "limited",
        "source": "https://modern-css.com/staggered-animations-without-nth-child-hacks/",
        "confidence": 0.54,
        "autofix": "no",
    },
    "prefers-reduced-motion-missing": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/reduced-motion-without-javascript-detection/",
        "confidence": 0.7,
        "autofix": "no",
    },
    "sass-variables": {
        "support": "baseline-wide",
        "source": "https://modern-css.com/theme-variables-without-a-preprocessor/",
        "confidence": 0.5,
        "autofix": "no",
    },
    "class-state-toggle": {
        "support": "behavior",
        "source": DEFAULT_SOURCE,
        "confidence": 0.38,
        "autofix": "no",
    },
}


def should_skip_dir(path: Path, root: Path) -> bool:
    rel_parts = path.relative_to(root).parts if path != root else ()
    rel = "/".join(rel_parts)
    return path.name in IGNORE_DIRS or rel in IGNORE_DIRS


def iter_files(root: Path, extensions: set[str]) -> Iterable[Path]:
    if root.is_file():
        if root.suffix.lower() in extensions:
            yield root
        return

    for current, dirs, files in os.walk(root):
        current_path = Path(current)
        dirs[:] = [d for d in dirs if not should_skip_dir(current_path / d, root)]
        for name in files:
            path = current_path / name
            if path.suffix.lower() in extensions:
                yield path


def line_number(content: str, index: int) -> int:
    return content.count("\n", 0, index) + 1


def compact_snippet(content: str, start: int, end: int) -> str:
    snippet = " ".join(content[start:end].strip().split())
    if len(snippet) > 140:
        return snippet[:137] + "..."
    return snippet


def metadata_for(pattern_id: str) -> dict[str, object]:
    return PATTERN_METADATA.get(
        pattern_id,
        {
            "support": "unknown",
            "source": DEFAULT_SOURCE,
            "confidence": 0.4,
            "autofix": "no",
        },
    )


def build_finding(pattern: Pattern, path: Path, root: Path, content: str, match: re.Match[str]) -> dict[str, object]:
    metadata = metadata_for(pattern.id)
    return {
        "file": relative_path(path, root),
        "line": line_number(content, match.start()),
        "id": pattern.id,
        "category": pattern.category,
        "risk": pattern.risk,
        "support": metadata["support"],
        "confidence": metadata["confidence"],
        "autofix": metadata["autofix"],
        "source": metadata["source"],
        "suggestion": pattern.suggestion,
        "snippet": compact_snippet(content, match.start(), match.end()),
    }


def scan_file(path: Path, root: Path) -> list[dict[str, object]]:
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        content = path.read_text(encoding="utf-8", errors="ignore")

    suffix = path.suffix.lower()
    findings: list[dict[str, object]] = []
    for pattern in PATTERNS:
        if suffix not in pattern.extensions:
            continue
        if pattern.id == "prefers-reduced-motion-missing":
            if re.search(r"prefers-reduced-motion", content, re.IGNORECASE):
                continue
            match = pattern.regex.search(content)
            if match:
                findings.append(build_finding(pattern, path, root, content, match))
            continue
        for match in pattern.regex.finditer(content):
            findings.append(build_finding(pattern, path, root, content, match))
    return findings


def relative_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def render_markdown(findings: list[dict[str, object]]) -> str:
    if not findings:
        return "# Modern CSS Audit\n\nNo matching legacy patterns found.\n"

    by_risk: dict[str, int] = {}
    by_category: dict[str, int] = {}
    for finding in findings:
        by_risk[finding["risk"]] = by_risk.get(finding["risk"], 0) + 1
        by_category[finding["category"]] = by_category.get(finding["category"], 0) + 1

    lines = [
        "# Modern CSS Audit",
        "",
        f"Total findings: {len(findings)}",
        "",
        "By risk: " + ", ".join(f"{key}={value}" for key, value in sorted(by_risk.items())),
        "By category: " + ", ".join(f"{key}={value}" for key, value in sorted(by_category.items())),
        "",
        "| Location | Pattern | Risk | Support | Confidence | Autofix | Suggestion |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    for finding in findings:
        location = f"{finding['file']}:{finding['line']}"
        suggestion = str(finding["suggestion"]).replace("|", "\\|")
        pattern = f"`{finding['id']}`"
        source = f"[source]({finding['source']})"
        detail = f"{suggestion}<br>{source}"
        lines.append(
            f"| `{location}` | {pattern} | {finding['risk']} | {finding['support']} | "
            f"{finding['confidence']} | {finding['autofix']} | {detail} |"
        )

    return "\n".join(lines) + "\n"


def render_text(findings: list[dict[str, object]]) -> str:
    if not findings:
        return "No matching legacy patterns found.\n"
    chunks = []
    for finding in findings:
        chunks.append(
            "\n".join(
                [
                    f"{finding['file']}:{finding['line']} [{finding['risk']}] {finding['id']}",
                    f"  support: {finding['support']} | confidence: {finding['confidence']} | autofix: {finding['autofix']}",
                    f"  source: {finding['source']}",
                    f"  {finding['suggestion']}",
                    f"  snippet: {finding['snippet']}",
                ]
            )
        )
    return "\n\n".join(chunks) + "\n"


def parse_extensions(raw: str | None) -> set[str]:
    if not raw:
        return DEFAULT_EXTENSIONS
    extensions = set()
    for item in raw.split(","):
        item = item.strip().lower()
        if not item:
            continue
        extensions.add(item if item.startswith(".") else f".{item}")
    return extensions


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit CSS and frontend files for legacy style patterns.")
    parser.add_argument("path", nargs="?", default=".", help="Project root or file to scan.")
    parser.add_argument("--format", choices=["markdown", "json", "text"], default="text")
    parser.add_argument("--extensions", help="Comma-separated extension allowlist, for example css,scss,tsx.")
    parser.add_argument("--max-findings", type=int, default=300, help="Stop after this many findings.")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    extensions = parse_extensions(args.extensions)
    findings: list[dict[str, object]] = []

    for file_path in iter_files(root, extensions):
        findings.extend(scan_file(file_path, root if root.is_dir() else root.parent))
        if len(findings) >= args.max_findings:
            findings = findings[: args.max_findings]
            break

    findings.sort(key=lambda item: (str(item["file"]), int(item["line"]), str(item["id"])))

    if args.format == "json":
        print(json.dumps(findings, indent=2))
    elif args.format == "markdown":
        print(render_markdown(findings), end="")
    else:
        print(render_text(findings), end="")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
