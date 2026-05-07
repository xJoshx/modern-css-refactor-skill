# Browser Support Gate

Use this gate before applying modern CSS or HTML features. Browser support is date-sensitive; when internet access is available, verify against current sources rather than relying only on this skill.

## Support Tiers

- `baseline-wide`: The feature is Baseline Widely available or otherwise established across the project's supported browsers. It can be used directly when the project's Browserslist is modern and no product-specific browser requirement contradicts it.
- `baseline-new`: The feature is interoperable in the current core browser set, but older devices or browser versions may miss it. Use with fallback, `@supports`, or explicit project approval.
- `limited`: The feature is not supported across all relevant engines or has important gaps. Do not replace working production code with it; use only as progressive enhancement or recommendation.
- `behavior`: Browser support is not the main risk. The replacement changes semantics, interaction, focus, keyboard behavior, accessibility, routing, SSR, analytics, or component API.
- `unknown`: Current support was not verified. Do not auto-apply; report it as a recommendation with a verification task.

## Verification Workflow

1. Discover the project's browser contract.
   - Check `package.json` `browserslist`, `.browserslistrc`, `browserslist` config files, `vite`, `next`, `postcss`, `babel`, `stylelint`, and design-system docs.
   - If available, run `npx browserslist` from the project without installing new packages. If it cannot run, read the config manually.
   - Watch for non-Baseline targets: embedded WebViews, in-app browsers, kiosk devices, enterprise browser versions, email clients, old Android, and old iOS.

2. Verify the feature.
   - Prefer the project's existing tooling when present: Stylelint browser compatibility plugins, Browserslist, PostCSS preset-env, or local `@mdn/browser-compat-data`.
   - With web access, check MDN Baseline badges and compatibility tables, web.dev Baseline pages, Can I Use, WebStatus, or the WebDX `web-features` data.
   - Record the verification source in the review note when the feature is `baseline-new`, `limited`, or `unknown`.

3. Choose the edit posture.
   - Use direct replacement only when both risk and support are strong.
   - Use fallback-first declarations for value/property upgrades:

```css
.panel {
  min-height: 100vh;
  min-height: 100dvh;
}
```

   - Use `@supports` when old browsers need a functional layout:

```css
.media {
  position: relative;
  padding-block-start: 56.25%;
}

@supports (aspect-ratio: 16 / 9) {
  .media {
    aspect-ratio: 16 / 9;
    padding-block-start: 0;
  }
}
```

4. Avoid false confidence.
   - Baseline does not cover assistive technology behavior, older browser releases, all WebViews, performance, or product UX.
   - Mark a finding as `behavior` when the native feature changes markup or interaction, even if browser support looks good.
   - Do not remove fallbacks just because a feature is Baseline unless the project explicitly no longer supports the fallback browsers.

## Useful Baseline Queries

Browserslist supports Baseline queries in current versions:

```text
baseline widely available
baseline newly available
baseline 2024
baseline widely available with downstream
```

Use these only if the installed Browserslist version understands them. Otherwise, treat them as guidance and verify through MDN/WebDX/Can I Use.
