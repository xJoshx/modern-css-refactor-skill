# Modernization Map

Source inspiration: [modern-css.com: All comparisons](https://modern-css.com/#all-comparisons), also recorded in `sources.md`, which catalogs old CSS or JavaScript workarounds and their native CSS or HTML replacements. Use this map as a review checklist, then verify against the project browser targets before making risky edits.

Support posture is a starting point, not a frozen compatibility promise. Re-check `browser-support.md` and current MDN/WebDX/Can I Use data for `baseline-new`, `limited`, `behavior`, or high-impact production changes.

## Priority Model

Prefer automatic edits when the change is local, readable, visually equivalent, and `baseline-wide` for the target project. Leave recommendations when the replacement affects component API, markup, JavaScript behavior, accessibility, or support for non-evergreen browsers.

Risk shorthand:

- `safe`: usually editable after reading nearby code.
- `progressive`: apply with fallback or `@supports`.
- `manual`: recommend or implement only after confirming behavior.

Support shorthand:

- `baseline-wide`: eligible for direct use in modern evergreen projects.
- `baseline-new`: use with fallback or explicit browser-target confirmation.
- `limited`: recommend or progressive-enhance only.
- `behavior`: support is not the main risk; semantics and UX are.
- `unknown`: verify before use.

## Layout

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| Absolute centering with `top`, `left`, and `transform: translate(-50%, -50%)` | Parent grid or flex centering with `place-items`, `justify-content`, and `align-items` | manual | baseline-wide | Keep absolute positioning when overlay geometry depends on it. |
| Padding-top ratio boxes with absolutely positioned children | `aspect-ratio` | safe | baseline-wide | Check replaced element sizing and object cropping. |
| Child margins, negative margins, or `:last-child` spacing cleanup | `gap` on flex/grid parent | safe | baseline-wide | Preserve external margins that participate in surrounding layout. |
| Four offset declarations for overlays | `inset` shorthand | safe | baseline-wide | Keep physical sides if only one axis changes. |
| `left`/`right`, `margin-left`, `padding-right` for directional UI | Logical properties like `inset-inline`, `margin-inline`, `padding-inline` | progressive | baseline-wide | Confirm RTL support is desired. |
| Viewport breakpoint ladder for reusable components | `@container` queries | progressive | baseline-new | Needs containment and parent-size intent. |
| Duplicated nested grid columns | `subgrid` | progressive | baseline-new | Verify support and inherited track behavior. |
| Float layout and clearfix utilities | Flexbox, grid, or flow-root | manual | baseline-wide | Floats may be intentional for text wrap or legacy email constraints. |
| `height: 100vh` mobile panels | `100dvh`, `100svh`, or `100lvh` | progressive | baseline-wide | Use fallback first: `min-height: 100vh; min-height: 100dvh;`. |
| JavaScript sticky header toggles | `position: sticky` | manual | behavior | JS may also hide, pin, or change nav state. |
| Carousel libraries for simple scrollable strips | CSS scroll snap, scroll buttons, or scroll markers | manual | limited | Keep JS for complex pagination, virtualization, analytics, and unsupported navigation controls. |
| Background-image used for semantic images | `img` or `picture` plus `object-fit` | manual | behavior | Requires markup and accessibility review. |
| Tooltip/dropdown positioning libraries | CSS anchor positioning | manual | limited | Keep library when collision handling or old browser support matters. |

## Typography

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| Manual heading line breaks or JS text balancing | `text-wrap: balance` | progressive | baseline-new | Good for short headings; confirm that author-directed line breaks are not intentional. |
| Paragraph orphan/widow hacks | Pretty wrapping features where supported | progressive | limited | Verify property support before applying broadly. |
| Media-query font-size ladders | `clamp()` fluid type | safe | baseline-wide | Keep min and max aligned to existing scale. |
| Invisible custom font loading | `font-display: swap` or project-approved fallback strategy | safe | baseline-wide | Preserve brand-critical font loading choices if intentional. |
| Multiple static font files for many weights | Variable fonts | manual | baseline-wide | Requires asset and licensing changes. |
| Multiline truncation with JS or old WebKit box hacks | `line-clamp` | progressive | baseline-new | Check browser targets and content accessibility. |
| Drop caps using float, huge font-size, and margin tweaks | `initial-letter` | progressive | limited | Validate browser support and typographic fit. |
| Button text optical centering with line-height/padding tweaks | Text box trimming features | progressive | limited | Use only when supported or behind enhancement. |

## Color And Theming

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| Sass `mix()`, `lighten()`, `darken()`, or JavaScript color utilities | `color-mix()` or relative color syntax | progressive | baseline-new | Verify color space, contrast, and token pipeline. |
| HSL/hex palettes that drift perceptually | OKLCH tokens | manual | baseline-new | Token migrations can change brand color meaning. |
| Separate dark-mode token blocks | `color-scheme` and `light-dark()` where supported | progressive | limited | Preserve explicit theme override behavior. |
| Fully rebuilt checkboxes, radios, and ranges for color only | `accent-color` | progressive | baseline-wide | Confirm custom shape, hit target, and contrast are not required. |
| Opacity overlays for glass effects | `backdrop-filter` with fallback background | progressive | baseline-new | Watch contrast and performance. |
| Manual contrast calculations | Emerging contrast functions where supported | progressive | limited | Keep tested accessible token pairs as fallback. |

## Selectors And Cascade

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| JavaScript parent traversal for styling | `:has()` | progressive | baseline-new | Confirm selector cost and state ownership. |
| Repeated selector prefixes | `:is()` or `:where()` | safe | baseline-wide | Use `:where()` when zero specificity is desired. |
| Specificity escalation and `!important` chains | Cascade layers with `@layer` | manual | baseline-new | Layer adoption is architectural; avoid partial churn. |
| Heavy reset selectors | `:where()` reset selectors | safe | baseline-wide | Make sure component overrides still win. |
| Mouse-triggered focus outlines | `:focus-visible` | progressive | baseline-wide | Never remove keyboard focus styling; verify the existing focus model. |
| BEM or wrapper-only scoping | `@scope` | manual | limited | Do not rewrite project naming conventions casually. |
| Modernizr-style feature classes | `@supports` | progressive | baseline-wide | Keep JS detection when behavior, not style support, is tested. |

## HTML And Native Controls

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| Custom accordion JavaScript | `details` and `summary` | manual | behavior | Review animation, keyboard behavior, analytics, and styling. |
| Mutually exclusive accordion state code | `details name` | manual | limited | Verify support and expected grouping. |
| Modal libraries for basic dialogs | Native `dialog` | manual | behavior | Check focus trap, inert background, ESC, light-dismiss, portals, and SSR. |
| Dropdown toggles for simple menus | Popover API | manual | baseline-new | Verify keyboard/menu semantics for the use case. |
| Autocomplete widgets for small static lists | `datalist` | manual | behavior | Keep custom UI for async search or rich results. |
| JavaScript image lazy loading | `loading="lazy"` | safe | baseline-wide | Do not lazy-load likely LCP images. |
| JavaScript form validation styling | `:user-invalid` and related selectors | progressive | baseline-new | Confirm validation UX and messages. |
| JavaScript textarea autoresize | `field-sizing: content` | progressive | limited | Keep script fallback when support is required. |
| Mobile keyboard detection code | `inputmode` and `enterkeyhint` | safe | baseline-wide | Preserve actual input type semantics. |

## Animation And Scroll

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| JS `scroll` listeners only to toggle sticky/snapped visual state | Scroll-state queries or sticky CSS | manual | limited | Keep JS when it drives data, analytics, or complex state. |
| IntersectionObserver only for offscreen rendering | `content-visibility: auto` | progressive | limited | Keep observer when data loading is involved. |
| JS or libraries for scroll-linked decorative animation | Scroll-driven animations | progressive | baseline-new | Respect `prefers-reduced-motion`. |
| `setTimeout` or `requestAnimationFrame` just to trigger entry classes | `@starting-style` | progressive | baseline-new | Keep JS when animation sequence is app state. |
| Opacity/visibility hacks for display transitions | `transition-behavior: allow-discrete` and discrete transitions | progressive | baseline-new | Preserve interaction and focus management. |
| Hardcoded `:nth-child()` delay ladders | `sibling-index()` where supported, or custom properties | progressive | limited | Support is not universal; custom props may remain clearer. |
| Cubic-bezier guesswork for multi-stop easing | `linear()` timing function | progressive | baseline-new | Keep existing easing if it is product-approved. |
| JavaScript motion path math | `offset-path` and related motion path properties | progressive | baseline-wide | Validate transform origin and reduced motion. |

## Workflow And Authoring

| Legacy pattern | Modern target | Risk | Support | Notes |
| --- | --- | --- | --- | --- |
| Sass/Less variables used only for runtime theme values | CSS custom properties | manual | baseline-wide | Keep preprocessor tokens when compile-time math or maps are central. |
| Sass/Less nesting only for selector structure | Native CSS nesting | progressive | baseline-new | Confirm build tool does not double-transform unexpectedly. |
| Untyped custom properties that should animate or validate | `@property` | progressive | baseline-new | Define syntax, inheritance, and initial value carefully. |
| Sass mixins/functions for reusable value logic | Native CSS functions where supported | progressive | limited | Browser support may make preprocessors the better choice today. |
| Inline style or class toggles only to pass numeric data | Typed `attr()` or custom properties | progressive | limited | Avoid if support would require duplicating logic. |

## Review Output Template

When reporting a review without editing, use:

```markdown
Finding: <pattern>
Location: <file:line>
Current cost: <specific maintenance, accessibility, or responsive issue>
Modern replacement: <native CSS/HTML feature>
Risk: safe | progressive | manual
Support: baseline-wide | baseline-new | limited | behavior | unknown
Support source: <MDN/WebDX/Can I Use/project Browserslist check>
Suggested next step: <edit, gate with @supports, or leave as recommendation>
```
