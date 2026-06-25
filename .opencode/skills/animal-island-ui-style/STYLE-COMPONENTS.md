# Animal Island UI · Component Style Details

> This file contains pixel-level CSS specifications for each component.
> For design tokens (colors, fonts, spacing, shadows, animations), see `SKILL.md` in this skill directory.

---

## Button

| Property      | small    | middle   | large    |
| ------------- | -------- | -------- | -------- |
| height        | 32px     | **45px** | 48px     |
| padding       | `0 16px` | `0 20px` | `0 32px` |
| font-size     | 12px     | 14px     | 16px     |
| border-radius | 12px     | **50px** | 24px     |
| border-width  | 2px      | 2px      | 2px      |

**Primary button exact values (only primary/danger-primary use 3D thick shadow):**

```css
color: #794f27;
background: #f8f8f0;
border-color: #f8f8f0;
font-weight: 600;
letter-spacing: 0.02em;
line-height: 1;
box-shadow: 0 5px 0 0 #bdaea0;

/* hover */
transform: translateY(-1px);
box-shadow: 0 6px 0 0 #bdaea0;

/* active */
transform: translateY(2px);
box-shadow: 0 1px 0 0 #bdaea0;

/* focus-visible */
outline: 2px solid #19c8b9;
outline-offset: 2px;

/* disabled */
opacity: 0.5;
```

**Default/dashed/text/link buttons (soft elevation):**

```css
/* Rest */
box-shadow: var(--animal-shadow-sm); /* 0 2px 4px 0 rgba(61,52,40,0.06) */

/* hover */
color: #19c8b9;
border-color: #19c8b9;
box-shadow: var(--animal-shadow-base); /* 0 3px 10px 0 rgba(61,52,40,0.10) */
transform: translateY(-1px);

/* active */
color: #11a89b;
border-color: #11a89b;
transform: translateY(0);
box-shadow: var(--animal-shadow-sm); /* Returns to rest state */
```

> Do not apply the primary `0 5px / 6px / 1px #bdaea0` shadow to default/dashed buttons — it makes the interface too heavy and cartoonish.

**Loading stripe animation (exact values):**

```css
background: #0ec4b6;
border: 4px solid #4de2da;
color: #fff;
background-image: repeating-linear-gradient(-45deg, #0ec4b6, #0ec4b6 10px, #01b0a7 10px, #01b0a7 20px);
background-size: 28.28px 28.28px;
animation: animal-btn-loading 1s linear infinite;

@keyframes animal-btn-loading {
    0% {
        background-position: 0 0;
    }
    100% {
        background-position: -28.28px 0;
    }
}
```

**Danger primary button:**

```css
color: #fff;
box-shadow: 0 5px 0 0 #c94444; /* error-active */
```

---

## Input

> ⚠️ **`shadow` prop defaults to `false`**: No shadow by default, the `box-shadow` values below only apply when `<Input shadow />` is explicitly enabled. Status (error/warning) shadows and focus yellow glow are not controlled by this prop.

| Property                          | small               | middle              | large               |
| --------------------------------- | ------------------- | ------------------- | ------------------- |
| height                            | 32px                | 40px                | 48px                |
| padding                           | `0 14px`            | `0 18px`            | `0 22px`            |
| font-size                         | 12px                | 14px                | 16px                |
| border-radius                     | 40px                | 50px                | 50px                |
| border-width                      | 2.5px               | 2.5px               | **3px**             |
| box-shadow (only `shadow={true}`) | `0 2px 0 0 #d4c9b4` | `0 3px 0 0 #d4c9b4` | `0 4px 0 0 #d4c9b4` |

**Exact color values:**

```css
background: rgb(247, 243, 223);
border: 2.5px solid #c4b89e;
/* Default no box-shadow; shadow={true} uses middle value 0 3px 0 0 #d4c9b4 */

/* Text */
color: #725d42;
font-weight: 500;
letter-spacing: 0.01em;

/* Placeholder */
color: #c4b89e;
font-weight: 400;

/* Prefix/suffix */
color: #a0936e;

/* Prefix margin-right */
margin-right: 6px;

/* Suffix margin-left */
margin-left: 6px;

/* Hover */
border-color: #a89878;
box-shadow: 0 3px 0 0 #c4b89e;

/* Focus */
border-color: #ffcc00;
box-shadow:
    0 3px 0 0 #e0b800,
    0 0 0 3px rgba(255, 204, 0, 0.15);

/* Disabled */
background: #ece8dc;
border-color: #d4c9b4;
box-shadow: none;
opacity: 0.6;
color: #c4b89e;

/* Error */
box-shadow: 0 3px 0 0 #c94444;

/* Warning */
box-shadow: 0 3px 0 0 #dba90e;
```

**Clear button:**

```css
width: 20px;
height: 20px;
margin-left: 4px;
color: #c4b89e;
font-size: 13px;
font-weight: 700;
border-radius: 50%;
transition: all 0.15s;
/* hover */
color: #725d42;
background: rgba(114, 93, 66, 0.1);
```

---

## Switch

**Default size:**

```css
min-width: 52px;
height: 28px;
border: 2.5px solid #c4b89e;
border-radius: 50px;
background: #d4c9b4;
box-shadow: inset 0 2px 4px rgba(114, 93, 66, 0.15);

/* Handle */
width: 21px;
height: 21px;
top: 50%;
left: 2px;
transform: translateY(-50%); /* Vertical center */
background: rgb(247, 243, 223);
border: 2.5px solid #bdaea0;
border-radius: 50%;
/* Handle no outer box-shadow, only border and track inset shadow layering */

/* On state */
background: #86d67a;
border-color: #6fba2c;
box-shadow: inset 0 2px 4px rgba(90, 158, 30, 0.2);
/* Handle after on left */
left: calc(100% - 24px);
border-color: #5a9e1e;

/* Focus-visible */
outline: 2px solid #ffcc00;
outline-offset: 2px;

/* Disabled */
opacity: 0.5;
```

**Small size:**

```css
min-width: 38px;
height: 20px;
border-width: 2px;
/* Handle */
width: 14px;
height: 14px;
top: 1px;
left: 1px;
box-shadow: 0 2px 0 0 #bdaea0;
/* On handle left */
left: calc(100% - 16px);
box-shadow: 0 2px 0 0 #5a9e1e;
```

**Inner text (checkedChildren/unCheckedChildren):**

```css
font-size: 11px;
font-weight: 700;
color: #fff;
line-height: 1;
letter-spacing: 0.02em;
text-shadow: 0 1px 1px rgba(0, 0, 0, 0.1);
padding: 0 8px 0 28px; /* Off */
padding: 0 28px 0 8px; /* On */
/* Small version */
padding: 0 6px 0 20px;
font-size: 9px;
```

**Loading spinner:**

```css
width: 11px;
height: 11px;
border: 2px solid #6fba2c;
border-right-color: transparent;
border-radius: 50%;
animation: animal-spin 0.6s linear infinite;
/* Off state */
border-color: #a89878;
@keyframes animal-spin {
    to {
        transform: rotate(360deg);
    }
}
```

---

## Card

```css
/* Default */
border-radius: 20px;
background: rgb(247, 243, 223);
padding: 16px 24px;
color: #725d42;
font-weight: 500;
/* Default NO box-shadow (relies on border/pattern for hierarchy, not hover shadow) */
transition: all 0.3s ease;
/* Hover */
transform: translateY(-2px);

/* Dashed type */
border: 2px dashed #e8dcc8;
background: rgb(250, 248, 242);
box-shadow: none;

/* Pattern overlay (pattern !== 'none', pure CSS, no png/svg) */
/* Double radial-gradient dot pattern + same-tone 1.5px solid border + pastel light base,
   13 named colors (default/app-pink/purple/app-blue/app-yellow/app-orange/
   app-teal/app-green/app-red/lime-green/yellow-green/brown/warm-peach-pink)
   same as Card.color, but renders as light dot "wallpaper" not solid color block. */
/* Example: pattern="app-pink" */
background:
    radial-gradient(circle, rgba(248, 166, 178, 0.18) 1.5px, transparent 1.5px) 0 0/28px 28px,
    radial-gradient(circle, rgba(255, 200, 210, 0.12) 1px, transparent 1px) 7px 7px/14px 14px,
    #fde4e8;
border: 1.5px solid #f8a6b2;
color: #a85565;
/* When color and pattern are both set, pattern visually overrides color */
```

> Old `Card type="title"` removed in v0.9.x, use standalone `<Title>` component for chapter headings.

---

## Title (Ribbon Chapter Heading)

Replaces old `Card type="title"`, renders game-style ribbon banner: swallowtail两端 + fold shadow triangles + raised front main body.
Source: `src/components/Title/title.module.less`.

```css
/* Default (green color scheme, can be overridden by .color-*) */
--rf: #27d039; /* front */
--rb: #20992a; /* back swallowtail */
--rk: #115017; /* fold shadow */
--rt: #fff; /* text color */

font-family: Nunito, 'Noto Sans SC', sans-serif;
font-weight: 800; /* outer wrapper */
/* .ribbonText inner text font-weight 900; padding-top 0.11em CJK optical alignment */

/* Ribbon body */
display: inline-flex;
height: 2em;
padding: 0 1.6em;
letter-spacing: 0.04em;
filter: drop-shadow(0 0.08em 0.12em rgba(0, 0, 0, 0.05));

/* Swallowtail (left/right) — clip-path fishtail shape */
.ribbonBackLeft {
    clip-path: polygon(100% 0%, 100% 100%, 0% 100%, 30% 50%, 0% 0%);
}
.ribbonBackRight {
    clip-path: polygon(0% 0%, 100% 0%, 70% 50%, 100% 100%, 0% 100%);
}
width: 1.7em;
height: 1.7em;
bottom: -0.4em;

/* Fold shadow — CSS border triangle */
.ribbonFoldLeft {
    border-width: 0 0.95em 0.45em 0;
    border-color: transparent var(--rk) transparent transparent;
}
.ribbonFoldRight {
    border-width: 0 0 0.45em 0.95em;
    border-color: transparent transparent transparent var(--rk);
}

/* Front main body */
.ribbonFront {
    inset: 0 0.1em;
    border-radius: 0.2em;
    transform: perspective(11.5em) rotateX(3deg);
}
```

Sizes (`SIZE_MAP` injected via inline `font-size`; all internal `em` scale automatically):

| size   | font-size |
| ------ | --------- |
| small  | 14px      |
| middle | 20px      |
| large  | 28px      |

13 color overrides: add `.color-app-pink` / `.color-purple` / `.color-app-blue` / `.color-app-yellow` / `.color-app-orange` / `.color-app-teal` / `.color-app-green` / `.color-app-red` / `.color-lime-green` / `.color-yellow-green` / `.color-brown` / `.color-warm-peach-pink` to wrapper; each class overrides `--rf / --rb / --rk / --rt` four variables. See `title.module.less` end for 13 `.color-*` definitions.

Example:

```less
.color-app-yellow {
    --rf: #f7cd67;
    --rb: #d4a030;
    --rk: #8a6010;
    --rt: #725d42;
}
.color-purple {
    --rf: #b77dee;
    --rb: #9050d0;
    --rk: #5a1a9a;
    --rt: #fff;
}
```

---

## Collapse

```css
/* Outer card */
border-radius: 18px;
border: 2px solid #9f927d;
margin-bottom: 12px;
/* Disabled */ opacity: 0.6;

/* Question bar */
padding: 16px 24px;
gap: 12px;

/* Icon circle */
width: 28px; height: 28px;
background: #19c8b9;
color: #fff;
border-radius: 50%;
font-size: 18px; font-weight: 700;
box-shadow: 0 2px 4px rgba(25, 200, 185, 0.3);
/* Expanded */ transform: rotate(180deg);

/* Leaf decoration */
opacity: 0.5;
/* Expanded */ opacity: 1; transform: rotate(45deg);

/* Question text */
font-size: 16px; font-weight: 600; line-height: 1.4;

/* Answer expand (CSS Grid trick, no JS) */
display: grid;
grid-template-rows: 0fr;
transition: grid-template-rows 0.3s cubic-bezier(0.4, 0, 0.2, 1);
/* Expanded */ grid-template-rows: 1fr;
/* Inner */ overflow: hidden;

/* Answer text */
padding: 0 24px;
font-size: 14px; line-height: 1.7;
/* After expand padding-bottom */ 24px;
```

---

## Tabs

```css
/* Outer container */
.tabs {
    background: rgb(247, 243, 223);
    border-radius: 20px;
    border: 2px solid #9f927d;
    overflow: hidden;
}

/* Tab list */
.tabList {
    display: flex;
    gap: 4px;
    padding: 12px;
    background: rgba(255, 255, 255, 0.6);
    border-bottom: 2px solid #c4b89e;
}

/* Tab item */
.tabItem {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    background: transparent;
    border: none;
    border-radius: 50px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    color: #8a7b66;
    transition: all 0.2s ease;
}
/* Hover */
.tabItem:hover {
    background: rgba(25, 200, 185, 0.1);
    color: #725d42;
}
/* Active state — solid teal capsule + cream text */
.tabItem.active {
    background: #0cc0b5;
    color: #fff9e3;
    font-weight: 600;
}
.tabItem.active-shadow {
    box-shadow: 0 3px 0 0 #d4c9b4; /* Only when shadow opt-in enabled */
}

/* Tab icon */
.tabIcon {
    font-size: 10px;
}
/* Icon scales on active */
.tabItem.active .tabIcon {
    transform: scale(1.2);
}

/* Leaf decoration animation */
.tabLeaf {
    position: absolute;
    right: -6px;
    top: -3px;
    font-size: 12px;
    animation: leafWiggle 2s ease-in-out infinite;
}
/* leafAnimation={false} adds tabLeafStatic class to remove animation */

@keyframes leafWiggle {
    0%,
    100% {
        transform: rotate(0deg);
    }
    25% {
        transform: rotate(-10deg);
    }
    75% {
        transform: rotate(10deg);
    }
}

/* Content area */
.tabContent {
    padding: 24px;
    animation: fadeIn 0.25s ease;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(4px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
```

---

## Modal

**SVG clip-path complete path d value (exact blob outline):**

```jsx
<svg style={{ position: 'absolute', width: 0, height: 0 }} aria-hidden>
    <defs>
        <clipPath id="animal-modal-clip" clipPathUnits="objectBoundingBox">
            <path
                d="M0.501,0.005 L0.501,0.005 L0.523,0.005 L0.549,0.006
        C0.704,0.01,0.796,0.017,0.825,0.027
        L0.827,0.028
        C0.872,0.045,0.939,0.044,0.978,0.17
        C1,0.254,1,0.365,0.99,0.505
        L0.988,0.513
        C0.979,0.558,0.971,0.598,0.965,0.633
        C0.956,0.689,0.979,0.77,0.964,0.865
        C0.953,0.928,0.921,0.966,0.869,0.979
        C0.821,0.986,0.773,0.992,0.726,0.995
        L0.712,0.996 L0.694,0.997
        C0.648,1,0.586,1,0.507,1
        L0.501,1 L0.464,1
        C0.385,1,0.325,0.998,0.283,0.995
        C0.234,0.992,0.184,0.987,0.133,0.979
        C0.081,0.966,0.05,0.928,0.039,0.865
        C0.023,0.77,0.047,0.689,0.037,0.633
        C0.031,0.595,0.023,0.552,0.013,0.505
        C-0.006,0.365,-0.002,0.254,0.024,0.17
        C0.064,0.045,0.13,0.045,0.174,0.028
        L0.175,0.028
        C0.204,0.017,0.303,0.009,0.474,0.005
        L0.501,0.005"
            />
        </clipPath>
    </defs>
</svg>
```

**Modal exact styles:**

```css
/* Overlay */
background: rgba(0, 0, 0, 0.35);
animation: animal-fade-in 0.25s ease;
z-index: 1000;

/* Dialog container */
max-width: calc(100vw - 32px);
max-height: calc(100vh - 64px);
animation: animal-zoom-in 0.3s ease;

/* Clipped content area */
clip-path: url(#animal-modal-clip);
background: rgb(247, 243, 223);
color: rgb(128, 115, 89);
padding: 48px 48px 32px 48px;

/* Title */
font-size: 28px;
font-weight: 700;
color: rgba(114, 93, 66, 1);
padding-bottom: 15px;

/* Close button */
width: 32px;
height: 32px;
font-size: 22px;
color: rgba(114, 93, 66, 0.6);
border-radius: 50%;
transition: all 0.2s;
/* Hover */
background: rgba(114, 93, 66, 0.1);
color: rgba(114, 93, 66, 1);

/* Body */
font-size: 20px;
font-weight: 600;
line-height: 1.6;
color: #8a7b66;
padding-bottom: 20px;

/* Footer */
gap: 12px;

/* Normal button */
height: 40px;
padding: 0 24px;
font-size: 18px;
border: 2px solid rgba(114, 93, 66, 0.3);
border-radius: 39.81px;
transition: all 0.2s;
line-height: 1;
/* Hover */
border-color: rgba(114, 93, 66, 0.6);
background: rgba(114, 93, 66, 0.08);

/* Primary button (confirm) */
color: rgba(114, 93, 66, 1);
background: rgba(255, 204, 0, 1); /* Game yellow! */
border-color: rgba(255, 204, 0, 1);
/* Hover */
background: rgba(255, 204, 0, 0.85);
border-color: rgba(255, 204, 0, 0.85);
```

---

## Time

```css
/* Container */
display: flex; align-items: center;
gap: 20px;
padding: 16px 36px;
background: linear-gradient(180deg, #fff 0%, #f8f8f0 100%);
border: 3px solid #d4cfc3;
border-radius: 18px;
animation: ac-fade-up 0.5s ease-out;

/* Date block (right separator) */
padding-right: 24px;
border-right: 3px solid rgba(159, 146, 125, 0.35);

/* Weekday */
color: #6fba2c;
font-weight: 900; font-size: 14px;
letter-spacing: 1.5px;

/* Month/Day */
color: #8b7355;
font-weight: 800; font-size: 22px;

/* Time digits */
color: #8b7355;
font-weight: 900; font-size: 48px;
letter-spacing: 2px;

/* Colon (blinking) */
font-size: 48px; color: #8b7355;
position: relative; top: -0.08em;
margin: 0 1px;
animation: blink 1s step-end infinite;

@keyframes blink { 50% { opacity: 0; } }

/* Responsive 768px */
padding: 12px 20px; gap: 12px;
.acWeekday → font-size: 11px;
.acMonthday → font-size: 16px;
.acTime / .acColon → font-size: 32px;
```

---

## Phone (NookPhone)

**Shell (fixed size, not responsive):**

```css
.phone {
    width: 527px;
    height: 788px;
    background: #f8f4e8; /* Cream */
    border-radius: 136px; /* Super large radius, approximates capsule */
    overflow: hidden;
}
.homeScreen {
    height: 100%;
    padding-top: 40px;
    background: #f8f4e8;
    background-size: 100% 200%;
    animation: grasswave 8s ease-in-out infinite;
    display: flex;
    flex-direction: column;
    align-items: center;
}
@keyframes grasswave {
    0%,
    100% {
        background-position: 0% 0%;
    }
    50% {
        background-position: 0% 100%;
    }
}
```

**Top time bar:**

```css
.dateDisplay {
    padding: 0 70px 31px 70px;
    text-align: center;
}
.dateDisplayHeader {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: 2px;
    color: #dddbcc;
}
.blink {
    font-size: 32px;
    font-weight: 800;
    color: #dddbcc;
    animation: blink 1s steps(1) infinite;
    vertical-align: text-bottom;
}
@keyframes blink {
    0%,
    50% {
        opacity: 1;
    }
    51%,
    100% {
        opacity: 0;
    }
}
.dayText {
    font-size: 48px;
    font-weight: 800;
    color: #725c4e;
    letter-spacing: 2px;
    height: 56px;
    margin-top: 20px;
}
```

**3×3 App grid:**

```css
.appsGrid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 32px;
    padding: 8px;
    flex: 1;
    align-content: center;
    justify-content: center;
}
.appItem {
    width: 123px;
    height: 123px;
    border-radius: 45px; /* Rounded square */
    position: relative;
    display: flex;
    justify-content: center;
    align-items: center;
}
.appItem:hover .appIcon {
    animation: iconBounce 0.3s ease-in-out forwards;
}
.appIcon {
    width: 100%;
    height: 100%;
    background-repeat: no-repeat;
    background-position: center;
    background-size: 70% auto;
}
.appItemOffset {
    overflow: hidden;
}
.appIconOffset {
    transform: translateY(10px);
}

@keyframes iconBounce {
    0% {
        transform: scale(1) rotate(0deg);
    }
    50% {
        transform: scale(1.2) rotate(-5deg);
    }
    100% {
        transform: scale(1.1) rotate(-4deg);
    }
}
```

**App data structure (`src/components/Phone/Phone.tsx`):**

| id           | iconClass        | background | offset | hasNewMessage |
| ------------ | ---------------- | ---------- | ------ | ------------- |
| camera       | iconCamera       | `#B77DEE`  |        | ✓             |
| app          | iconApp          | `#889DF0`  | ✓      |               |
| critterpedia | iconCritterpedia | `#F7CD67`  |        |               |
| diy          | iconDiy          | `#E59266`  |        |               |
| shopping     | iconDesign       | `#F8A6B2`  |        |               |
| variant      | iconMap          | `#82D5BB`  |        | ✓             |
| design       | iconVariant      | `#8AC68A`  |        |               |
| map          | iconHelicopter   | `#FC736D`  |        |               |
| chat         | iconChat         | `#D1DA49`  |        |               |

Each iconClass binds a `background-image: url('./img/icon-*.svg')`, `iconApp` specially uses `background-size: 100% auto` (others are `70% auto`). Available icon resources: `icon-miles/camera/chat/critterpedia/design/diy/helicopter/map/shopping/variant.svg`, plus status icons `wifi.svg` / `location.svg` / `page.svg`.

**Badge (new message):**

```css
.badge {
    position: absolute;
    top: 0;
    left: 0;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: #ff544a;
    border: 5px solid #f8f4e8; /* Cream border, forms game-style badge */
}
```

**Bottom status icons:**

```css
.iconWifi {
    width: 79px;
    height: 29px;
    background: url('./img/wifi.svg') center/contain no-repeat;
}
.iconLocation {
    width: 36px;
    height: 36px;
    background: url('./img/location.svg') center/contain no-repeat;
}
.iconPage {
    width: 65px;
    height: 32px;
    background: url('./img/page.svg') center/contain no-repeat;
}
.pageIndicator {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-top: 74px;
}
```

**Behavior:** Internal `useEffect + setInterval(1000)` updates time, `12-hour + AM/PM + zero-padded minutes`, colon blinks 1s cycle. Component has no business callbacks, pure display.

---

## Footer

```tsx
<Footer />              // Default: forest (tree, height 60px)
<Footer type="sea" />   // Sea wave (height 80px)
```

```less
.footer {
    width: 100%;
    height: 80px;
    background: url('./img/footer-sea.svg') center/contain no-repeat;
}
.tree {
    background-image: url('./img/footer-tree.webp');
    height: 60px;
    background-size: cover;
    background-position: bottom center;
}
```

- `sea`: SVG wave illustration, `viewBox="0 0 1440 186"`, multi-color (coral `#EC7175`, sea blue `#327A93`, light blue `#98D2E3`, deep teal `#008077`, etc.)
- `tree`: webp forest silhouette, placed at page bottom.

---

## Divider

```tsx
<Divider type="line-brown" />  // Default
<Divider type="line-teal" />
<Divider type="line-white" />
<Divider type="line-yellow" />
<Divider type="wave-yellow" />
```

```less
.divider {
    width: 100%;
    height: 12px;
    background: url('./img/divider-line-brown.svg') center/contain no-repeat;
}
.line-teal {
    background-image: url('./img/divider-line-teal.svg');
}
.line-white {
    background-image: url('./img/divider-line-white.png');
}
.line-yellow {
    background-image: url('./img/divider-line-yellow.svg');
}
.wave-yellow {
    background-image: url('./img/wave-yellow.svg');
}
```

Default SVG color reference: `#D8D0C3` (cream brown), `viewBox="0 0 297 14"`.

---

## Cursor

```tsx
<Cursor>
    <App /> {/* All elements within become game finger cursor */}
</Cursor>
```

Style file is **plain CSS** (not module):

```css
.animal-cursor,
.animal-cursor * {
    cursor:
        url('./cursor-icon.png') 4 0,
        auto !important;
}
```

- `cursor-icon.png` hotspot coordinates `(4, 0)`
- Uses `!important` to override default cursor; `className` directly on root `<div>`, class name fixed as `animal-cursor`

---

## Typewriter

```tsx
<Typewriter speed={90} trigger={openCount} autoPlay onDone={() => ...}>
  <p>First line <strong>bold</strong></p>
  <p>Second line</p>
</Typewriter>
```

Props:

| name       | type          | default | Description |
| ---------- | ------------- | ------- | ----------- |
| `children` | `ReactNode`   | —       | Content to type out character by character, **preserves original element structure/line breaks/styles** |
| `speed`    | `number (ms)` | `90`    | Milliseconds per character |
| `trigger`  | `unknown`     | —       | Value change restarts animation (usually modal open count or incrementing key) |
| `autoPlay` | `boolean`     | `true`  | `false` shows full content immediately |
| `onDone`   | `() => void`  | —       | Playback complete callback |

**Implementation notes:**

- `countText(node)`: Recursively counts pure text length of ReactNode
- `renderTruncated(node, state)`: Recursively truncates by remaining char count, `React.cloneElement` preserves original node and styles
- `useEffect` depends on `[total, speed, trigger, autoPlay]`, internal `setInterval` increments `count` step by step
- **No style file**, wraps no extra DOM (returns `<>...</>`), zero layout impact

---

## Checkbox

Props:

| name           | type                             | default        | Description |
| -------------- | -------------------------------- | -------------- | ----------- |
| `options`      | `CheckboxOption[]`               | —              | **Required**; each item `{ label, value, disabled? }` |
| `value`        | `Array<string \| number>`        | —              | Controlled selected values |
| `defaultValue` | `Array<string \| number>`        | `[]`           | Uncontrolled default values |
| `size`         | `'small' \| 'middle' \| 'large'` | `'middle'`     | Size |
| `disabled`     | `boolean`                        | `false`        | Disable all items |
| `direction`    | `'horizontal' \| 'vertical'`     | `'horizontal'` | Layout direction |
| `onChange`     | `(values) => void`               | —              | Selection change |

**Size table (box square):**

| Property       | small   | middle      | large   |
| -------------- | ------- | ----------- | ------- |
| Width/height   | 18×18px | **22×22px** | 28×28px |
| border-width   | 2px     | 2.5px       | 3px     |
| Label font-size | 12px    | 14px        | 16px    |
| Check font-size | 11px    | 13px        | 16px    |

**Exact styles:**

```css
/* Group */
display: flex; flex-wrap: wrap;
gap: 12px;                                 /* Horizontal */
/* Vertical */ flex-direction: column; gap: 8px;

/* Item */
display: inline-flex; align-items: center;
gap: 8px;
cursor: pointer;
transition: all 0.25s cubic-bezier(0.4,0,0.2,1);

/* Box (unchecked) */
background: rgb(247, 243, 223);
border: 2.5px solid #c4b89e;
border-radius: 8px;
display: inline-flex; align-items: center; justify-content: center;

/* Box hover */
border-color: #19c8b9;
transform: translateY(-1px);

/* Box focus-visible */
outline: 2px solid #ffcc00; outline-offset: 2px;

/* Checked */
background: #19c8b9;
border-color: #11a89b;
/* Checked hover */ background: #3dd4c6; border-color: #19c8b9;

/* Checkmark ✓ */
color: #fff; font-weight: 700; line-height: 1;
animation: animal-checkbox-pop 0.15s cubic-bezier(0.4,0,0.2,1);

@keyframes animal-checkbox-pop {
  0%   { transform: scale(0.4); opacity: 0; }
  60%  { transform: scale(1.2); }
  100% { transform: scale(1);   opacity: 1; }
}

/* Label */
color: #725d42; font-weight: 500;
letter-spacing: 0.01em;
/* Item hover */ label color: #794f27;

/* Disabled (single item or whole group) */
cursor: not-allowed;
opacity: 0.55;
/* Box */ background: #f0ece2; border-color: #d4c9b4; transform: none !important;
/* Label */ color: #c4b89e;
```

---

## CodeBlock

Props:

| name        | type            | default | Description |
| ----------- | --------------- | ------- | ----------- |
| `code`      | `string`        | —       | **Required**; raw source string, internally auto-tokenizes JSX/TS for highlighting |
| `style`     | `CSSProperties` | —       | Merges and overrides default dark theme |
| `className` | `string`        | —       | Custom class name |

**Default theme (hardcoded in component, not Less):**

```css
padding: 20px 24px;
background: #2b2118;
border: 1px solid #3d3028;
border-radius: 20px;
font-size: 14px;
line-height: 1.7;
font-family: 'SF Mono', 'Fira Code', 'Cascadia Code', Consolas, monospace;
font-weight: 600;
color: #e8d5bc;
white-space: pre;
overflow: auto;
tab-size: 4;
```

**Token palette (`COLORS` constant):**

| token     | Color     | Covers |
| --------- | --------- | ------ |
| comment   | `#6b5e50` | `/* */`, `//` |
| string    | `#a8d4a0` | Backtick / single/double quotes, numbers |
| keyword   | `#d4a0e0` | `import/export/const/return/async/...`, `true/false/null/undefined` |
| react     | `#e06c75` | `React/useState/useEffect/FC/ReactNode/CSSProperties/...` |
| component | `#80c0e0` | PascalCase identifiers (JSX component names, type names) |
| func      | `#61afef` | Lowercase identifier followed by `(` |
| prop      | `#e8c87a` | Identifier followed by `=` (JSX props / assignment) |
| jsx       | `#f0a870` | `<Tag`, `</Tag`, `/>` |
| operator  | `#d4b896` | `{}[]();,` and `+-\*/=<>&| ^~?:` etc |
| default   | `#e8d5bc` | Remaining text |

> No `language` prop supported; non-JS/TS code (Python/Shell/SQL) will be colored by generic rules, display may be inaccurate. No copy button, line numbers, or word-wrap.

---

## Radio

Source: `src/components/Radio/radio.module.less`.

| Property         | small   | middle  | large                        |
| ---------------- | ------- | ------- | ---------------------------- |
| Outer box size   | 18×18px | 22×22px | 28×28px                      |
| Border radius    | 12px    | 14px    | 16px (**rounded square, not circle**) |
| Border width     | 2px     | 2px     | 2px                          |
| Inner check size | 10×10px | 12×12px | 16px font-size               |
| Label font-size  | 12px    | 14px    | 16px                         |

```css
/* Default (unchecked) */
background: rgb(247, 243, 223);
border: 2px solid #c4b89e;

/* Hover */
border-color: #19c8b9;
transform: translateY(-1px);

/* Checked */
background: #19c8b9; /* @primary-color */
border-color: #11a89b; /* @primary-color-active */
/* Inner white check pop animation */
@keyframes radio-pop {
    0% {
        transform: scale(0.4);
        opacity: 0;
    }
    60% {
        transform: scale(1.2);
    }
    100% {
        transform: scale(1);
        opacity: 1;
    }
}
/* Duration 0.15s ease (@motion-duration-fast) */

/* Label */
color: #725d42;
font-weight: 500;
letter-spacing: 0.01em;
/* Checked label */
color: #794f27;

/* Focus-visible */
outline: 2px solid #f5c31c; /* Note: Radio uses @focus-yellow=#f5c31c, not Checkbox/Input's #ffcc00 */
outline-offset: 2px;

/* Disabled */
opacity: 0.55;
cursor: not-allowed;
background: #f0ece2;
border-color: #d4c9b4;
/* Label */
color: #c4b89e;

/* Group layout */
/* Horizontal */
display: flex;
gap: 12px;
/* Vertical */
display: flex;
flex-direction: column;
gap: 8px;
```

---

## Tooltip

Source: `src/components/Tooltip/tooltip.module.less`. `default` and `island` are two **completely different** visuals, do not confuse.

**Default variant (standard warm bubble):**

```css
background: rgb(247, 243, 223); /* @tooltip-bg */
border: 2px solid #c4b89e; /* @tooltip-border */
border-radius: 16px; /* @border-radius-sm */
padding: 6px 12px;
max-width: 240px;

font-size: 12px;
font-weight: 500;
line-height: 1.5;
letter-spacing: 0.01em;
color: #725d42;

box-shadow: 0 3px 10px rgba(61, 52, 40, 0.1); /* @shadow-base */
z-index: 100;

/* Distance from trigger */
gap: 10px;
/* Entry animation: translateY 4px → 0, smooth show/hide */

/* Triangle arrow */
size: 8px;
border-radius: 2px; /* 8px diamond, border-radius 2px — not 6px */
```

**Island variant (transparent organic bubble):**

```css
background: transparent; /* Container transparent, no border no shadow */
border: none;
box-shadow: none;
/* Note: island is NOT Modal blob clip-path — it's transparent container + internal content自带气泡 */

/* Content area */
padding: 12px 20px;
max-width: 280px;
font-weight: 600;
line-height: 1.55;
text-align: center;

/* Arrow: 14px circle (borderless) or 10px diamond (bordered) */
.islandArrow {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    filter: drop-shadow(0 4px 14px rgba(121, 79, 39, 0.14));
}
```

Placement 12 types: `top` / `top_start` / `top_end` / `bottom` / `bottom_start` / `bottom_end` / `left` / `left_start` / `left_end` / `right` / `right_start` / `right_end`.

---

## Loading (Full-screen Overlay)

Source: `src/components/Loading/loading.module.less`. **Project has no GSAP / MotionPath**, all implemented with native CSS + SVG `stroke-dasharray`.

```css
/* Container */
position: absolute; /* Not fixed — constrained by nearest positioned parent */
inset: 0;
background: black; /* Not #f8f8f0 */
overflow: hidden;

/* Reveal mask (disappearing mask radius transition) */
--mask-r: 0;
mask: radial-gradient(circle at center, transparent var(--mask-r), black calc(var(--mask-r) + 1px));
/* When active=false, transitions --mask-r to large value, gets circular fade effect */

/* SVG spinner */
color: #19c8b9; /* @primary-color mint teal */
animation: spin 1s linear infinite;
@keyframes spin {
    to {
        transform: rotate(360deg);
    }
}

/* Inner circle dash animation */
animation: dash 1.5s ease-in-out infinite;
@keyframes dash {
    0% {
        stroke-dasharray: 1, 150;
        stroke-dashoffset: 0;
    }
    50% {
        stroke-dasharray: 90, 150;
        stroke-dashoffset: -35;
    }
    100% {
        stroke-dasharray: 90, 150;
        stroke-dashoffset: -124;
    }
}
```

> Button inline loading stripe (`-45deg` mint stripe 28.28px) belongs to Button component, do not confuse with `<Loading>` full-screen overlay.

---

## Table

Source: `src/components/Table/table.module.less`. **Outer shell has no solid border**; row separation uses `::after` dashed line; hover row is diagonal teal stripe.

```css
/* Outer wrapper */
background: rgb(247, 243, 223);
border-radius: 20px;
padding: 6px; /* Only 6px padding, no border */
box-sizing: border-box;

/* Header cell */
padding: 16px 20px;
font-size: 14px;
font-weight: 700;
color: #725d42; /* Not #794f27 */
letter-spacing: 0.02em;
/* Header bottom separator (::after dashed) */
border-image: none;
&::after {
    content: '';
    border-bottom: 1px dashed rgb(240, 232, 216);
    /* dash pattern: 6px on / 6px off */
}

/* Body cell */
padding: 14px 20px; /* No fixed row height 48px — determined by padding */
font-size: 14px;
font-weight: 500;
color: #725d42;
line-height: 1.6;
/* Row bottom separator same 1px dashed (6/6) rgb(240,232,216) */

/* Striped even rows */
background: rgba(248, 248, 240, 0.6); /* Not rgba(247,243,223,0.5) */

/* Row hover — diagonal teal stripe + inner rounded clip */
background: repeating-linear-gradient(-45deg, rgba(25, 200, 185, 0.6) 0 10px, rgba(14, 196, 182, 0.6) 10px 20px);
background-size: 28.28px 28.28px;
clip-path: inset(0 0 0 0 round 30px);
color: #3d2e1e;

/* Empty state */
padding: 60px 20px;
text-align: center;
color: #9f927d;
/* Icon */
opacity: 0.5;

/* Loading overlay */
background: rgba(247, 243, 223, 0.8);
backdrop-filter: blur(2px);
/* Spinner */
color: #19c8b9;
```

---

## WeddingInvitation

Source: `src/components/WeddingInvitation/weddingInvitation.module.less`. This is a **special card**: envelope shell + bottom tear-off lottery ticket + floating leaf animation, overall uses `forwardRef` to expose `exportAsImage(filename?)`, export via `modern-screenshot`.

```css
/* Envelope shell */
max-width: 420px; /* Not 600px */
padding: 56px 36px var(--lottery-h, 160px); /* Top/side 56px+36px; bottom reserves lottery ticket height */
border-radius: 16px;

/* Multi-layer background: radial gradient + image, not solid #FAF6E8 */
background:
    radial-gradient(...) /* Multi-layer spotlight */,
    url(envelope-texture.png);

/* Shadow via filter (drop-shadow), easier to work with irregular clipping */
filter: drop-shadow(0 10px 24px rgba(61, 52, 40, 0.18));
/* Inner stroke */
box-shadow: inset 0 0 0 2px rgba(114, 93, 66, 0.12);

/* Top fine dot texture */
&::before {
    background: radial-gradient(circle, ... 14px 14px);
    opacity: 0.55;
}

/* Inner dashed border (organic irregular rounded corners) */
&::after {
    border: 1.5px dashed rgba(114, 93, 66, 0.35);
    border-radius: 22px 20px 24px 22px / 20px 24px 22px 20px;
}

/* Bottom lottery ticket (160px tear strip) */
.lottery {
    height: 160px; /* --lottery-h */
    padding: 38px 36px 18px;
    background: rgb(247, 243, 223);
    /* 1.6px brown dot matrix 10×5px */
    background-image: radial-gradient(circle, rgba(114, 93, 66, 0.7) 1.6px, transparent 1.6px);
    background-size: 10px 5px;
    /* Tear shadow */
    box-shadow: inset 0 4px 6px -3px rgba(61, 52, 40, 0.18);
    /* Circular punch hole (envelope and ticket seam) */
    --notch: 14px;
}

/* 4 corner leaves: drop-shadow + ±25° / ±115° rotation */
.cornerLeaf {
    filter: drop-shadow(0 2px 3px rgba(61, 52, 40, 0.15));
}

/* Floating small decorations */
@keyframes float {
    0%,
    100% {
        transform: translateY(0) rotate(0deg);
    }
    50% {
        transform: translateY(-6px) rotate(8deg);
    }
}
animation: float 4.5s ease-in-out infinite;
/* Multiple decorations use staggered delay: 0s / 0.6s / 1.2s / 0.3s / 1s */

/* Banner separator line */
.bannerLine {
    width: 64px;
    height: 2px;
    background: linear-gradient(to right, transparent, #725d42, transparent);
}
```

> When exporting PNG, Chromium doesn't read `document.fonts`, need to insert `@font-face` as `<style>` child node into screenshot root node — see `exportAsImage` `embedFontStyles` logic in `src/components/WeddingInvitation/WeddingInvitation.tsx`.
