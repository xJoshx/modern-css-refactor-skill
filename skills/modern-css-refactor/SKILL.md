---
name: modern-css-refactor
description: Audit, review, and refactor legacy CSS, SCSS, Sass, Less, HTML, and frontend component styles into modern native CSS. Use when asked to modernize CSS, review stylesheets, replace old layout hacks, remove JavaScript-driven UI behavior that now has native CSS or HTML support, reduce specificity, improve responsive CSS, adopt container queries, logical properties, cascade layers, modern color syntax, modern typography, or apply safe CSS refactors based on current platform capabilities.
---

# Modern CSS Refactor

## Overview

Use this skill to turn legacy CSS into simpler native CSS while preserving behavior, accessibility, and the project's browser support contract. Treat modern CSS as a refactor target, not a fashion pass: apply changes only when they reduce complexity or fix a real limitation.

Primary source: `references/sources.md` records the external source used to build the modernization checklist.

## Workflow

1. Establish constraints before editing.
   - Read `package.json`, Browserslist config, build tooling, CSS framework usage, design tokens, and nearby style conventions.
   - Read `references/browser-support.md` and resolve a support tier before applying any feature that is not already established in the project.
   - If browser support is unclear, apply only `baseline-wide` local CSS swaps automatically. Gate `baseline-new` features behind fallbacks or `@supports`; leave `limited` or `unknown` features as recommendations unless the user explicitly accepts the target browser tradeoff.
   - Preserve public class names, CSS module exports, Tailwind utility contracts, and design-system token APIs unless the user asks for a larger migration.

2. Audit candidate files.
   - Prefer `rg --files` and targeted searches for `.css`, `.scss`, `.sass`, `.less`, `.pcss`, `.html`, `.jsx`, `.tsx`, `.vue`, and `.svelte`.
   - Optionally run `scripts/audit_css_patterns.py <project-root> --format markdown` for a first-pass report.
   - Read `references/modernization-map.md` when deciding which old patterns have credible modern replacements.

3. Classify each finding.
   - `safe`: mostly mechanical and behavior-preserving, such as padding aspect-ratio hacks, repeated inset offsets, flex/grid child spacing with margin hacks, `:focus` refinements, or `100vh` mobile viewport issues.
   - `progressive`: valuable but needs fallback or `@supports`, such as container queries, scroll-driven animations, anchor positioning, `light-dark()`, `@scope`, or newer form/control styling.
   - `manual`: changes markup, interaction behavior, JavaScript ownership, accessibility, or browser support assumptions, such as replacing custom modals, carousels, dropdown libraries, scroll spy code, or animation state machines.
   - Support tier: `baseline-wide`, `baseline-new`, `limited`, `behavior`, or `unknown`. Never let a `safe` risk label override a weak support tier.

4. Refactor conservatively.
   - Keep the smallest diff that removes the hack.
   - Keep fallback declarations before modern declarations when support is mixed.
   - Prefer native CSS or HTML over JavaScript only when semantics and accessibility remain at least as good.
   - Prefer custom properties, cascade layers, `:where()`, and lower-specificity selectors over adding `!important`.
   - Prefer logical properties for new directional spacing, but migrate existing physical `left/right` carefully if LTR-only layout is intentional.

5. Validate visually and behaviorally.
   - Run existing lint, unit, component, and browser tests when available.
   - For UI-heavy changes, inspect desktop and mobile viewports and check focus states, reduced-motion behavior, overflow, wrapping, form states, and RTL-sensitive layouts when relevant.
   - If a modern feature is outside the project's declared browser support, document the fallback or leave the finding as a recommendation.

## Editing Rules

- Do not rewrite a stylesheet wholesale just because modern syntax exists.
- Do not remove JavaScript behavior unless the native replacement covers keyboard, pointer, focus, escape/light-dismiss, history, and assistive technology expectations.
- Do not collapse design tokens into raw values; modernize token implementation only when the token API stays stable.
- Do not replace framework utilities with bespoke CSS unless the project already allows component CSS for that surface.
- Use `@supports` for progressive enhancements where older browsers should retain a functional layout.
- Keep vendor-prefixed fallbacks only when the target browser matrix still needs them.
- Treat Baseline as a compatibility signal, not a substitute for accessibility, assistive technology, performance, visual, or product-behavior testing.

## Common Commands

Run the bundled auditor from the skill folder:

```bash
python3 scripts/audit_css_patterns.py /path/to/project --format markdown
```

Limit output while exploring a large repo:

```bash
python3 scripts/audit_css_patterns.py /path/to/project --max-findings 80
```

## Resources

- `references/sources.md`: source attribution and refresh guidance.
- `references/browser-support.md`: browser support gate, Baseline/Browserslist workflow, and support-tier definitions.
- `references/modernization-map.md`: refactor opportunities organized by layout, typography, color, selectors, HTML, animation, and workflow.
- `scripts/audit_css_patterns.py`: dependency-free static scan for common legacy CSS and JavaScript-owned UI patterns.
