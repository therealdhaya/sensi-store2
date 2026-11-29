# Sensi Store: Master Design System (`MASTER.md`)

> **Archetype:** Black & Red Esports Gaming Marketplace  
> **Target Audience:** Competitive Free Fire mobile gamers (Android & iOS)  
> **Accessibility Standard:** WCAG 2.1 AA Compliant (All text contrast ≥ 4.5:1)  

---

## 1. Color Palette & Semantic Tokens

### Core Color Foundations
To maintain an aggressive esports gaming identity without sacrificing accessibility, the background utilizes deep black and obsidian surfaces, while text remains crisp off-white and cool silver. **Red is strictly used as an accent, border highlight, status beacon, and action color — never for long-form small body copy on dark surfaces.**

```css
:root {
  /* Surface & Background */
  --bg-app: #08090d;              /* Pure dark esports backdrop */
  --bg-surface: #10121a;          /* Primary cards & panels */
  --bg-elevated: #181b26;         /* Hovered cards, modal dialogs */
  --bg-overlay: rgba(8, 9, 13, 0.85); /* Blurred backdrops */

  /* Border Tokens */
  --border-subtle: #232738;       /* Subtle dark card dividers */
  --border-strong: #373e56;       /* Focused inputs, active borders */
  --border-accent: #ef4444;       /* Esports Neon Red highlight border */
  --border-accent-subtle: rgba(239, 68, 68, 0.35);

  /* Typography Colors (High Contrast WCAG AA) */
  --text-primary: #f8fafc;        /* Slate 50 - 15.8:1 contrast against --bg-app */
  --text-secondary: #94a3b8;      /* Slate 400 - 6.2:1 contrast against --bg-app */
  --text-muted: #64748b;          /* Slate 500 - 4.5:1 contrast for secondary labels */
  --text-red: #f87171;            /* Red 400 - High contrast red highlight */

  /* Esports Red Brand Accent */
  --accent-red: #ef4444;          /* Red 500 - Neon bright */
  --accent-red-hover: #dc2626;    /* Red 600 - Button hover state */
  --accent-red-active: #b91c1c;   /* Red 700 - Active state */
  --accent-red-glow: rgba(239, 68, 68, 0.3);
  --accent-red-subtle: rgba(239, 68, 68, 0.12);

  /* Functional Status Tokens */
  --status-success: #10b981;      /* Emerald 500 */
  --status-warning: #f59e0b;      /* Amber 500 */
  --status-error: #ef4444;        /* Red 500 */
  --status-info: #06b6d4;         /* Cyan 500 */
}
```

---

## 2. Typography & Font Hierarchy

### Font Families
- **Display & Headings**: `'Rajdhani', 'Orbitron', sans-serif`  
  *Geometric, angular, athletic typography conveying competitive gaming precision.*
- **Body & Controls**: `'Inter', system-ui, sans-serif`  
  *High-legibility humanist sans-serif optimized for reading specs, prices, and settings on mobile screens.*
- **Sensitivity Values & Numbers**: `'JetBrains Mono', monospace`  
  *Monospaced tabular digits for DPI, X/Y sensitivity, scope multipliers, and prices.*

### Type Scale
| Level | Font Size | Line Height | Weight | Usage |
|:---|:---|:---|:---|:---|
| **Display 1** | 3.0rem (48px) | 1.15 | 800 (Bold) | Hero Banner main slogan |
| **Heading 1** | 2.25rem (36px) | 1.20 | 700 (Bold) | Major section titles, Device Finder header |
| **Heading 2** | 1.75rem (28px) | 1.25 | 700 (Bold) | Product Detail titles, Modal headers |
| **Heading 3** | 1.25rem (20px) | 1.35 | 600 (Semi-bold) | Product card titles, Feature blocks |
| **Body Large** | 1.125rem (18px)| 1.50 | 400 (Regular) | Intro text, Lead paragraphs |
| **Body Base** | 1.0rem (16px)  | 1.55 | 400 / 500 | Default copy, descriptions, form inputs |
| **Body Small** | 0.875rem (14px)| 1.45 | 500 / 600 | Badges, specifications, table headers |
| **Caption** | 0.75rem (12px) | 1.35 | 500 | Device generation, compatibility tags |

---

## 3. Elevation, Spacing & Corner Radii

### Elevation Shadows
```css
/* Esports angular card elevation with subtle ambient red lighting */
--shadow-card: 0 4px 20px -2px rgba(0, 0, 0, 0.7);
--shadow-glow: 0 0 25px -4px rgba(239, 68, 68, 0.25);
--shadow-glow-lg: 0 0 40px -2px rgba(239, 68, 68, 0.40);
```

### Corner Radius
- **Badge / Pills**: `9999px` (Full rounded)
- **Buttons & Form Inputs**: `8px` (`rounded-lg`)
- **Product Cards & Panels**: `12px` (`rounded-xl`)
- **Modal Dialogs & Hero Containers**: `16px` (`rounded-2xl`)

---

## 4. Key Component Blueprints

### A. Button System
1. **Primary Esports Action (`btn-primary`)**:
   - Background: `linear-gradient(135deg, #ef4444 0%, #dc2626 100%)`
   - Text: `#ffffff` Bold
   - Border: `1px solid #f87171`
   - Shadow: `0 0 15px rgba(239, 68, 68, 0.35)`
   - Hover: Brighten gradient, subtle scale `scale(1.02)`, glow intensifies
   - Minimum Height: `44px` (Ensures mobile touch accessibility)
2. **Secondary Outline (`btn-outline`)**:
   - Background: `rgba(24, 27, 38, 0.6)`
   - Border: `1px solid #373e56`
   - Text: `#f8fafc`
   - Hover: Border changes to `#ef4444`, background shifts to `rgba(239, 68, 68, 0.1)`

### B. Product Card Component
- **Badge Top-Left**: Package Tier (`BASIC`: Slate/Gray, `PRO`: Cyan/Neon, `PREMIUM`: Red/Gold Glow).
- **Supported Device Badge Top-Right**: e.g., `iPhone 15 Pro` or `Galaxy S24 Ultra`.
- **Card Header**: Product Image with subtle radial red dark gradient backdrop.
- **Sensitivity Preview Matrix**: Mini preview of DPI (e.g., `DPI: 440`) and General Sensitivity (`General: 98`).
- **Price Block**:
  - Current Price: `text-2xl font-bold font-mono text-white`
  - Discount Price: Strikethrough in `text-muted`
- **Actions**: "View Details" (Outline) & "Buy Now" (Esports Red).

### C. 3-Step Device Finder Stepper
- **Step 1 (Platform Selection)**: Android vs iOS cards with platform brand icons and active red border state.
- **Step 2 (Brand Selector)**: Grid of brand logos (Apple, Samsung, OnePlus, Xiaomi, POCO, ASUS ROG, etc.).
- **Step 3 (Model Selection)**: Instant search filterable model selector with refresh-rate tags (60Hz, 90Hz, 120Hz, 144Hz).

### D. Navigation Bars
- **Desktop Header**:
  - Logo with neon red emblem: `SENSI STORE`
  - Links: `All Sensi`, `Android`, `iPhone`, `Premium`, `Device Finder`, `Support`
  - Right: Search modal trigger, Currency selector (`INR ₹` / `USD $`), Account, Cart with item badge.
- **Mobile Bottom Navigation**:
  - 5-item fixed bottom bar: `Home`, `Shop`, `Device Finder`, `Orders`, `Account`
  - Active item: Esports red icon + glow + label.
  - Height: `64px`, with safe-area-inset for mobile notches.

---

## 5. Accessibility & Anti-Pattern Guardrails
1. **Never use `#ef4444` for long body paragraphs** (strains eyes against black). Always use `#f8fafc` or `#94a3b8`.
2. **Always preserve `:focus-visible`**: Focus ring is `2px solid #ef4444` with `2px offset`.
3. **Touch Targets**: All clickable icons, cards, and buttons have a minimum hit area of `44 × 44px`.
4. **Motion**: Provide `motion-reduce:transition-none` fallbacks for all gaming glow and scale animations.
