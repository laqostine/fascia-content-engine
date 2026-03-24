# FASCIA — Visual Identity Guide
> Version 1.0 · March 2026

---

## 01. DESIGN PHILOSOPHY

**"Clinical Precision meets Aesthetic Obsession"**

The visual language must speak to someone who:
- Appreciates a sleek dark UI (they use dark mode by default)
- Respects data and measurement (numbers as design elements)
- Finds the standard gym-app red/orange/neon aesthetic repulsive
- Wants to feel like they're using a medical-grade tool, not an app

The aesthetic reference point is: **high-end medical imaging software meets performance lab**.
Think DEXA scan interfaces, sports science dashboards, Formula 1 telemetry.

NOT: motivational fitness app. NOT: wellness/yoga brand. NOT: startup "clean white" minimal.

---

## 02. COLOR SYSTEM

### Primary Palette

| Role | Name | Hex | Usage |
|------|------|-----|-------|
| Background | Void Black | `#09090f` | Page, hero, main surface |
| Surface 1 | Deep Navy | `#0e0e18` | Cards, panels, elevated surfaces |
| Surface 2 | Dark Slate | `#12121f` | Input fields, nested surfaces |
| Surface 3 | Midnight | `#1f1f2e` | Borders, dividers, secondary surface |
| Accent | Clinical Teal | `#14B8A6` | Primary action, active states, key data |
| Accent Dark | Deep Teal | `#0D9488` | Hover states, pressed, shadow glow |
| Accent Glow | Teal Halo | `rgba(20,184,166,0.15)` | Glow effects, focus rings |
| Text Primary | Ice White | `#eef0f6` | Headlines, primary text |
| Text Body | Steel Gray | `#a1a1b5` | Body copy, descriptions |
| Text Muted | Zinc | `#6b6b85` | Labels, captions, metadata |
| Text Ghost | Slate | `#4a4a65` | Disabled, placeholder |

### Severity Colors (data only — not brand colors)

| Severity | Color | Hex |
|----------|-------|-----|
| Normal | Emerald | `#10B981` |
| Mild | Amber | `#F59E0B` |
| Moderate | Orange | `#F97316` |
| Severe | Red | `#EF4444` |

### Color Philosophy

**Why teal?**
Teal sits at the exact intersection of clinical credibility (medical blue-green) and aesthetic sophistication (not "gym red," not "wellness green"). It reads as: *precision instrument*. When the audience sees teal on black, they think: Whoop, Levels, Oura — premium biometric tools. That's the exact positioning.

**Why so dark?**
The umax/optimization community lives in dark mode. Their Notion boards are dark. Their terminals are dark. They associate dark UI with seriousness and technical depth. Light mode is for consumer apps. Dark mode is for tools that mean business.

**Why no gradient rainbow?**
Competitors use gradients because they think they look modern. Our audience sees through it. One sharp accent on near-black is more premium than any gradient.

---

## 03. TYPOGRAPHY

### Font Stack

```
Display:  Bebas Neue    — All-caps impact headings, section labels
Body:     Inter         — UI text, body copy, form elements
Mono:     JetBrains Mono — Data values, measurements, code labels, tags
Serif:    Libre Baskerville — Pull quotes, callout text (italic only)
```

### Type Scale & Usage

| Element | Font | Size | Weight | Case |
|---------|------|------|--------|------|
| Hero heading | Bebas Neue | `clamp(3rem, 9vw, 7rem)` | 400 | UPPER |
| Section heading | Bebas Neue | `2.5rem–4rem` | 400 | UPPER |
| Page labels | JetBrains Mono | `10–11px` | 500 | UPPER + tracked |
| Body text | Inter | `14–16px` | 400 | Sentence |
| Data values | JetBrains Mono | `20–48px` | 700 | — |
| Captions | JetBrains Mono | `9–10px` | 400 | UPPER + tracked |
| Pull quotes | Libre Baskerville | `18–24px` | 400i | Sentence |

### Typography Rationale

**Bebas Neue**: The audience recognizes it from training content, physique photography, and serious athletic brands. It signals: this isn't a toy. The all-caps treatment gives data hierarchy — when you see "ROOT CAUSE" in Bebas Neue at 7rem, you know it's the main event.

**JetBrains Mono for data**: Every measurement in this app is a number. Numbers deserve a typeface built for them. JetBrains Mono's tabular numerals ensure "4.2mm" aligns perfectly in grids. It also signals technical credibility — developers and data people use JetBrains Mono.

**Inter for body**: Not Inter because it's default (we explicitly rejected that logic for display) — Inter here because it's genuinely the best humanist sans for small UI text. It's invisible when it works.

---

## 04. VISUAL ELEMENTS

### The Fascia Network (3D)

The 3D fascia node-fiber network is the **signature visual**. It appears in:
- Hero background (primary placement)
- Loading states (simplified version)
- Marketing materials
- Social media headers

The network represents:
- The biological substrate we're analyzing (literal fascia tissue)
- The interconnected nature of compensation patterns (everything is connected)
- Precision and data (nodes = measurement points)

**Color treatment of network:**
- Fiber lines: warm cream `#D4B896` at 10% opacity — like real collagen fibers
- Nodes: `#EDE8DC` at 65% — junction points
- Meridian tubes: teal-blue spectrum — the Anatomy Trains overlaid on raw tissue
- Background: void black — the body as dark space

### Data as Design

Measurements and grades should be designed as **hero visual elements**, not hidden in tables:
- Grade letters (A/B/C/D/F) should be large, with matching color rings
- Score numbers (87/100) should use `font-data` at massive scale
- Severity indicators should use colored dots, not colored text blocks

The audience is data-literate. A large `4.2°` pelvic tilt number means more to them than a paragraph about it.

### Iconography

- No emoji (incompatible with clinical tone)
- No filled cartoon icons
- Use: thin line icons (Lucide or similar), monospace symbol characters, or geometric SVG marks
- Accent color sparingly on icons

### Photography / Imagery Direction

When using photos (marketing materials, social):
- Athletic bodies in natural light — not studio overdone gym photos
- Neutral/muted color grading (no oversaturated Instagram look)
- Side/front posture shots — the exact shots our app analyzes
- Before/after format works in this niche (real transformations, not stock)
- Male-forward (primary demographic) but inclusive

### Motion & Animation

- GSAP entrance: staggered word reveals, clip-path upward (already implemented)
- 3D scene: slow rotation + meridian pulse (already implemented)
- Data reveals: numbers should count up on appearance
- Transitions: fade + slide, never bounce or pop (too playful)
- Loading: dual-ring spinner in teal (already implemented)

---

## 05. BRAND MARKS

### Wordmark
```
FASCIA
```
Set in Bebas Neue, all caps, tracking: 0.1em
Subline: "POSTURAL ANALYSIS" in JetBrains Mono 10px, muted, tracked 0.2em

### Symbol / App Icon
A teal-to-cyan gradient square/circle containing the letter **F** in Bebas Neue.
The icon reads as clinical + bold. Simple enough for favicon, app store, social avatar.

### Color Variants
- Default: teal gradient on void black
- Light variant: teal on white (for light backgrounds in press/media)
- Mono: white on black (for embossing, merchandise, etc.)

---

## 06. COMPETITIVE VISUAL DIFFERENTIATION

| Brand | Their look | Our advantage |
|-------|-----------|---------------|
| PostureScreen | Clinical but dated, medical-blue, Windows 95 energy | Modern dark UI feels like a tool from the future |
| Generic fitness apps | Red/orange gradients, stock body photos | Teal + black = premium biometric, not gym |
| Wellness apps | Pastel, rounded, friendly | Our sharp edges signal seriousness to this audience |
| Biohacking brands (Whoop, Levels) | Dark + neon accent | We're in this tier visually — they understand the language |

---

## 07. TONE BOARD — REFERENCE AESTHETICS

These brands/products capture the visual/emotional register we're targeting:

1. **Whoop** — dark hardware + performance data, zero fluff
2. **Levels** (CGM metabolic health) — clinical precision, dark UI, serious data
3. **Formula 1 telemetry dashboards** — data density as beauty
4. **Oura Ring** — premium biometric, minimal, dark
5. **DEXA scan interfaces** — clinical imaging, colored overlays on dark backgrounds
6. **Conor Harris' course materials** — precise, anatomical, technical
7. **Athletic physique photography** — structure, symmetry, natural light

**NOT referencing:**
- Headspace / Calm (too soft)
- Nike / Under Armour (too mass market)
- BeachBody / Peloton (too motivational)
- Any "transform your life" wellness brand

---

## 08. SHAREABLE RESULTS CARD (Social Object)

The results card that users share should contain:

```
┌─────────────────────────────────────┐
│ FASCIA                    [F logo]   │
│ ─────────────────────────────────── │
│                                      │
│    B          87/100                 │
│  [ring]       POSTURE SCORE          │
│                                      │
│ ROOT CAUSE: Upper Crossed Syndrome  │
│                                      │
│ SHOULDER    4.2mm  ● mild           │
│ HIP TILT    2.1°   ● normal         │
│ HEAD TILT   3.8°   ● mild           │
│ FWD HEAD   28mm    ● moderate       │
│                                      │
│ fascia.app                           │
└─────────────────────────────────────┘
```

Dark card, teal grade ring, monospace data — designed to be screenshot-worthy.
When someone shares their grade, it's a status symbol *and* a referral loop.
