# Tailwind Legacy Compiler pipeline 🕰️

A robust, two-stage Python compilation pipeline designed to extract Tailwind CSS and transpile it for legacy browsers (IE11, iOS 9, Android 4.4 KitKat) and ancient tablet hardware.

Due to Tailwind's heavy reliance on modern CSS engines, compiling for legacy targets requires specialized handling. This pipeline automates the heavy lifting of polyfilling, vendor prefixing, and mathematical flattening.

---

## 🏗️ How It Works (The 2-Stage Architecture)

This script operates as a 1:1 directory mirroring pipeline without relying on slow Node.js parsers:

1. **Stage 1: The Extractor (Tailwind v3 CLI)**
   The Python orchestrator scans your source files (`.html`, `.jsx`, `.tsx`) file-by-file and passes them to the Tailwind v3 engine to extract modern, flat utility classes.
2. **Stage 2: The Transpiler (Lightning CSS via npx)**
   The intermediate CSS is immediately passed to Lightning CSS. Lightning reads your `.browserslistrc`, calculates legacy math, injects `-webkit-` and `-ms-` vendor prefixes, and outputs beautifully formatted (or minified), legacy-safe `.css` files mirroring your source structure.

---

## ✅ What This Pipeline CAN Do

* **Flat Color Math:** Converts modern `bg-blue-500/50` into legacy-safe `rgba(59, 130, 246, .5)`.
* **Vendor Prefixing:** Automatically adds `-webkit-` and `-ms-` to transitions, transforms, and flexbox properties based on your target browsers.
* **Micro-CSS Mirroring:** Instead of one massive CSS bundle that crashes legacy tablet memory, this pipeline creates a 1:1 map (e.g., `src/pages/home.tsx` -> `dist_styles/pages/home.css`).
* **Nest Flattening:** Removes modern native CSS nesting (`&:hover`) and outputs flat selectors.

---

## ❌ What This Pipeline CANNOT Do (Read carefully)

A CSS compiler cannot magically fix modern layout logic or front-end JS errors. **You must understand these boundaries:**

1. **Cannot Support Tailwind v4:** Tailwind v4 relies entirely on dynamic CSS variables (`@property`, `var(--tw-scale-x)`). You **must** use the Tailwind v3 compiler for this pipeline to work.
2. **Cannot Statically Polyfill Variables (Shadows/Transforms):** Because classes like `shadow-lg` and `hover:scale-105` rely on composable CSS variables, the compiler must leave the variables in the code. **Fix:** You must load a JS polyfill like `css-vars-ponyfill` on your frontend.
3. **Cannot Fix `flex gap`:** IE11/Legacy WebKit does not support `gap` for Flexbox. **Fix:** You must write your HTML using `space-x-4` or `space-y-4` instead.
4. **Cannot Fix CSS `grid` Auto-Placement:** Legacy IE11 grid does not auto-place items. **Fix:** Avoid `grid-cols-3` and use `flex flex-wrap` with percentage widths (e.g., `w-1/3`).
5. **Cannot Fix ES6 JS Crashes:** If your React/Next.js code outputs modern ES6 JavaScript, legacy tablets will throw a fatal error before the CSS even loads.

---

## 🛠️ Prerequisites

* **Python 3.6+** (For the orchestrator script)
* **Node.js** (Specifically `npx` to fetch the Lightning CSS transpiler)
* **Tailwind v3 CLI Binary:** Download the [Tailwind v3.4.x standalone executable](https://github.com/tailwindlabs/tailwindcss/releases) for your OS. Name it `tailwindcss-v3.exe` (or just `tailwindcss-v3` on Mac/Linux) and place it in the root folder.

---

## 📁 Required Project Structure

```text
your-project/
├── src/                      # Your raw HTML/React/Next.js files
├── tailwind.config.js        # Standard v3 config
├── .browserslistrc           # MUST include legacy targets (e.g., "IE 11", "iOS >= 9")
├── base.css                  # Contains @tailwind directives
├── tailwindcss-v3.exe        # The downloaded binary
└── converter.py              # The Python orchestrator script
```

## 💡 The "Legacy Tablet" Survival Guide

To guarantee your layout actually works on ancient devices, combine this pipeline with the following frontend setup:

1. **Add the CSS Variable Polyfill** 

Add this to your HTML `<head>` before your React/Next.js bundle loads to resolve shadows, rings, and transforms:

```html
<script src="/path-to-local/css-vars-ponyfill.min.js"></script>
<script>
  cssVars({ 
    onlyLegacy: true, // Only run on browsers that need it
    watch: true       // Support dynamic DOM updates
  });
</script>
```

2. ** Enforce Legacy Patterns via ESLint **
Prevent developers from writing unsupported code by adding a custom rule to your `.eslintrc.json`

```json
"no-restricted-syntax": [
  "error",
  {
    "selector": "Literal[value=/(^|\\s)(gap-\\d+|grid|grid-cols-\\d+|backdrop-blur-\\w+)(\\s|$)/]",
    "message": "LEGACY COMPATIBILITY: Do not use 'gap', 'grid', or 'backdrop-blur'. Use 'flex', 'space-x', and percentage widths."
  }
]
```