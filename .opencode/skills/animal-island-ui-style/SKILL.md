---
name: animal-island-ui-style
description: >
    Pixel-level style spec for animal-island-ui React component library. Use when:
    (1) Creating UI with Animal Crossing warm-parchment aesthetic;
    (2) Implementing or extending animal-island-ui visual language;
    (3) Needing exact hex/px/keyframe values for components;
    (4) Building custom components matching this design system.
    For API props and types, see animal-island-ui-usage skill.
---

# Animal Island UI Design Style Guide

> **Document division** (consult as needed when generating code / tuning styles):
>
> - `animal-island-ui-usage` skill — API manual: each component's props, types, defaults, legal values, disabled usage. **Check here first when writing code**.
> - `SKILL.md` (this document) — Pixel-level styles: design tokens, each component's exact CSS (hex/px/keyframe), Demo layout, new component dev template. **Check here when implementing/extending styles yourself**.
> - `DESIGN_PROMPT.md` — Prompt packs for external tools (v0 / Figma AI / Midjourney / DALL-E), including clip-path, color palette quick reference, disabled checklist. **Only when feeding another AI**.

## Overview

animal-island-ui is a React + TypeScript UI component library inspired by Animal Crossing.
Design language core: **warm earth tones + large rounded pill shapes + game button 3D feel + soft animations + geometric/organic shapes coexisting** (geometric: Title ribbon swallowtail clip-path; organic: Modal SVG blob, WeddingInvitation irregular dashed border).

- Source: `src/components/<ComponentName>/`
- Demo site: `demo/`
- Build: Vite (library mode) + `vite.config.ts` (lib) / `vite.config.demo.ts` (Demo)
- Style system: Less Modules + `src/styles/variables.less` design tokens

---

## 1. Design Tokens

### Color System

```less
// Primary (mint teal)
@primary-color: #19c8b9;
@primary-color-hover: #3dd4c6;
@primary-color-active: #11a89b;
@primary-color-bg: #e6f9f6;

// Text (warm brown)
@text-color: #794f27; // Main text (header/sidebar)
@text-color-body: #725d42; // Body text (inside components)
@text-color-secondary: #9f927d; // Secondary text
@text-color-muted: #8a7b66; // Light brown (modal body)
@text-color-disabled: #c4b89e; // Disabled

// Borders
@border-color: #9f927d;
@border-color-light: #c4b89e; // Input border
@border-color-hover: #a89878; // Input hover

// Background (cream white)
@bg-color: #f8f8f0; // Main background
@bg-color-content: rgb(247, 243, 223); // Content area (Modal, Card)
@bg-color-secondary: #f0e8d8;
@bg-color-disabled: #f0ece2;
@bg-color-input: rgb(247, 243, 223); // Input background
@bg-color-input-dis: #ece8dc; // Input disabled

// Status colors
@success-color: #6fba2c;
@success-color-active: #5a9e1e;
@warning-color: #f5c31c;
@warning-color-active: #dba90e;
@error-color: #e05a5a;
@error-color-active: #c94444;

// Game-specific colors
@focus-yellow: #ffcc00; // Focus highlight (not blue)
@focus-yellow-dark: #e0b800; // Focus shadow
@sidebar-active-bg: #b7c6e5; // Sidebar active background
@sidebar-hover-bg: #d6dff0; // Sidebar hover background

// 3D shadow colors
@shadow-btn: #bdaea0; // Button 3D shadow
@shadow-input: #d4c9b4; // Input 3D shadow
@shadow-switch-on: #5a9e1e; // Switch on 3D shadow
```

**NookPhone App Palette** (Card `color` prop values):

| color value     | background         | text color |
| --------------- | ------------------ | ---------- |
| default         | `rgb(247, 243, 223)` | `#725d42` |
| app-pink        | `#f8a6b2`            | `#fff`    |
| purple          | `#b77dee`            | `#fff`    |
| app-blue        | `#889df0`            | `#fff`    |
| app-yellow      | `#f7cd67`            | `#725d42` |
| app-orange      | `#e59266`            | `#fff`    |
| app-teal        | `#82d5bb`            | `#fff`    |
| app-green       | `#8ac68a`            | `#fff`    |
| app-red         | `#fc736d`            | `#fff`    |
| lime-green      | `#d1da49`            | `#3d5a1a` |
| yellow-green    | `#ecdf52`            | `#725d42` |
| brown           | `#9a835a`            | `#fff`    |
| warm-peach-pink | `#e18c6f`            | `#fff`    |

---

### Fonts

The project uses two Google Fonts round fonts, **must** be imported as follows:

```html
<!-- In index.html <head> -->
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link
    href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&family=Noto+Sans+SC:wght@400;500;700&display=swap"
    rel="stylesheet"
/>
```

Or in CSS/Less entry file:

```css
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&family=Noto+Sans+SC:wght@400;500;700&display=swap');
```

```css
font-family:
    Nunito,
    'Noto Sans SC',
    -apple-system,
    'PingFang SC',
    'Hiragino Sans GB',
    'Microsoft YaHei',
    sans-serif;
```

| Font            | Usage              | Google Fonts key    |
| --------------- | ------------------ | ------------------- |
| **Nunito**      | Main font, Latin   | `family=Nunito`     |
| **Noto Sans SC** | Chinese font, Simplified | `family=Noto+Sans+SC` |

Font weight levels:

- Body content: **500**
- Button text, titles, menu items: **600–700**
- Number emphasis (time digits, clock): **900**
- Placeholder / description text: **400**

Letter spacing: `letter-spacing: 0.01em` (body) / `0.02em` (button/title) / `1.5px` (weekday uppercase)

Do not use thin fonts (weight < 400) or monospace fonts.

---

### Spacing / Border Radius / Borders

```
Spacing: xs=4px  sm=8px  md=12px  lg=16px  xl=24px
Border radius: sm=12px  base=18px  lg=24px  pill=50px (buttons/inputs)
Borders: default 2px solid, inputs 2.5px, large inputs 3px
```

---

### Shadows

```css
/* Card/container shadows (warm tone, not cold black) */
box-shadow: 0 3px 10px 0 rgba(61, 52, 40, 0.1); /* Base */
box-shadow: 0 8px 24px 0 rgba(61, 52, 40, 0.14); /* Larger */
/* Card default NO box-shadow (relies on border/pattern for hierarchy, not hover shadow) */

/* Default/dashed/text/link button shadows (soft elevation — not 3D thick shadow) */
box-shadow: 0 2px 4px 0 rgba(61, 52, 40, 0.06); /* btn-default rest: --animal-shadow-sm */
box-shadow: 0 3px 10px 0 rgba(61, 52, 40, 0.1); /* btn-default hover: --animal-shadow-base */
/* active returns to --animal-shadow-sm, translateY(0) */

/* Game button 3D立体shadow (only primary/danger-primary buttons; Input only when shadow={true}; Switch only track inset shadow, handle no box-shadow) */
box-shadow: 0 5px 0 0 #bdaea0; /* primary button default */
box-shadow: 0 6px 0 0 #bdaea0; /* primary button hover */
box-shadow: 0 1px 0 0 #bdaea0; /* primary button active */
box-shadow: 0 5px 0 0 #c94444; /* danger-primary button default (hover 6 / active 1) */
box-shadow: 0 3px 0 0 #d4c9b4; /* Input shadow={true} middle */
box-shadow: 0 2px 0 0 #d4c9b4; /* Input shadow={true} small */
box-shadow: 0 4px 0 0 #d4c9b4; /* Input shadow={true} large */
/* Switch only track has inset shadow: inset 0 2px 4px rgba(114,93,66,0.15) (OFF) / inset 0 2px 4px rgba(90,158,30,0.20) (ON); handle no outer box-shadow */
```

> **Important**: Only primary-style buttons (including danger primary) use `0 5px 0 0` pixel-level 3D thick shadow; `default`/`dashed`/`text`/`link` use the soft elevation shadows above. Applying 3D shadow to all buttons makes the interface too heavy and cartoonish.

---

### Animations

```css
transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1); /* General */
transition: all 0.15s; /* Fast (clear button etc.) */
transition: all 0.3s ease; /* Card */
transition: grid-template-rows 0.3s cubic-bezier(0.4, 0, 0.2, 1); /* Collapse */

/* Hover: float up */
transform: translateY(-1px); /* Button / Input */
transform: translateY(-2px); /* Card */
/* Switch handle: always translateY(-50%) vertical center, no hover float */

/* Active: press down (game button feedback) */
transform: translateY(2px); /* Button active */

/* Appearance animations */
@keyframes animal-zoom-in {
    from {
        opacity: 0;
        transform: scale(0.92);
    }
    to {
        opacity: 1;
        transform: scale(1);
    }
}
@keyframes animal-fade-in {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
}
@keyframes ac-fade-up {
    from {
        opacity: 0;
        transform: translateY(8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
```

---

## 2. Component Details

For pixel-level CSS specifications for each component (Button, Input, Switch, Card, Title, Collapse, Tabs, Modal, Time, Phone, Footer, Divider, Cursor, Typewriter, Checkbox, CodeBlock, Radio, Tooltip, Loading, Table, WeddingInvitation), see `STYLE-COMPONENTS.md` in this skill directory.

---

## 3. Demo Layout Specifications

This is the actual layout values for the Demo site (`demo/App.tsx`), used to reproduce the complete page effect:

### Overall Layout

```css
/* Page background */
/* Home */
background:
    url(home_bg.svg) center/cover no-repeat,
    #7dc395;
/* Component page */
background: url(content_bg_pc.jpg) center fixed;

/* Sidebar */
width: 220px;
min-width: 220px;
background: url(menu_bg.svg) center/cover no-repeat;
```
