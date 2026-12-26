# Future Feature Plan: Visual AI-Ready Wagtail + DjinnUI CMS

> **Status:** Planned (Separate companion product / optional layer built *on top of* Microtools — not bundled into `microtools-core`).

## 1. Vision
An **Elementor-style visual page builder for Django & Wagtail**, powered by **DjinnUI** and **Tailwind CSS**, with live instant preview, drag-and-drop animations, AI-assisted section generation, and one-click **Microtools** backend plugin wiring.

## 2. Key Architectural Decisions
- **No raw JSON-blob page storage**: Uses **Wagtail** (`Page` tree + typed `StreamField` / structured Django models) for battle-tested migrations, search, and editorial workflows—avoiding the schema-evolution pain of custom JSON page builders.
- **Separate from `microtools-core`**: Microtools stays lightweight for API/SaaS builders; the CMS lives as its own installable product/package that consumes Microtools plugins as backend capabilities.
- **DjinnUI + Tailwind Foundation**: Every section and widget renders native DjinnUI components styled with Tailwind CSS (zero heavy React/Webpack SPA overhead).

## 3. Core Capabilities
### A. Visual Drag-and-Drop Canvas (Elementor-Style)
- Component & section palette (Hero, About, Features, Pricing, Testimonials, CTA, Forms) powered by DjinnUI.
- Drag-and-drop ordering on the page canvas with **instant live visual preview** (no manual save-and-rebuild cycle).
- Multi-page marketing site management (Home, About, Pricing, Blog, Landing Pages).

### B. Live Animation Studio (No Manual CSS Classes)
- Built-in **Animation Presets** (fade-up, slide-in, stagger, hover-lift, scroll-reveal) selectable visually per section or element.
- **Instant Animation Preview** directly in the builder canvas when hovering or applying an animation preset.

### C. AI Prompt-to-Template
- Describe a page or section in natural language (e.g., *"Add an animated About section with 3 team cards"*).
- AI selects and populates pre-built, validated **DjinnUI + Wagtail** section templates directly onto the canvas.

### D. Microtools Backend Plugin Wiring UI
- Visual **Plugin Switchboard** in the CMS/Admin to connect Microtools backend plugins to frontend pages without writing glue code:
  - `microtools-billing` → Pricing tables & checkout triggers
  - `microtools-auth` → Magic-link / OTP login modals
  - `microtools-orgs` → Multi-tenant / multi-site isolation (`org_id` per website)
  - `microtools-files` → Media & downloadable asset blocks
  - `microtools-notify` & `microtools-webhooks` → Lead/contact forms & CRM triggers
  - `microtools-audit` & `microtools-ratelimit` → Built-in compliance & form spam protection
