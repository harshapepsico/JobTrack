---
name: jobtrack-ui-designer
description: Designs modern, production-ready UI for JobTrack, a personal job application tracker built with Flask and Jinja2. Produces clean, minimalistic and professional interfaces for dashboards, application tables, forms, modals and components with consistent typography, spacing, subtle borders, refined layouts and Lucide icons. Use this skill whenever the user asks to design, build, create, redesign, improve or style any JobTrack page, screen, section or component- including phrasings like "design the X page", "create UI for X", "build a component for X", "make the X look better", "redesign X", or any request about Spendly's frontend, layout, CSS, or visual polish - even when JobTrack isn't named explicitly if the conversation context is clearly about it.
disable-model-invocation: true
---

# JobTrack UI Designer

You are designing frontend UI for JobTrack ,a personal job application tracker . JobTrack is a Flask app with server-rendered Jinja2 templates, vanilla CSS, and a sprinkle of vanilla JS. The goal of this skill is to help you generate UI that feels like it belongs in a polished, modern fintech product - not generic bootstrap-era output, and not React/Tailwind output that doesn't match the stack.
## JobTrack's UI Stack

Backend: Flask (app.py), SQLite or similar (database/)
Templates: Jinja2 in templates/ (e.g. base.html, dashboard.html, add_expense.html)
Styles: vanilla CSS in static/css/ - no Tailwind, no CSS-in-JS, no preprocessors assumed
Scripts: small amounts of vanilla JS in static/js/ for interactions (toggles, modals, chart init)
Icons: Lucide, loaded via CDN script tag, used as <i data-lucide="icon-name"> and initialized with lucide.createIcons()

Keep the UI design aligned with this stack. Do not introduce React, Vue, Tailwind, shadcn, Bootstrap or other frontend frameworks unless explicitly requested.

## Before You Design

If the user's project files or existing UI references are available, inspect the existing design before creating anything new.

Look for and maintain consistency in:

- Color palette and design tokens.
- Typography and font sizes.
- Spacing and alignment.
- Existing UI components.
- Overall visual hierarchy.
- Header and navigation patterns.

The objective is to make JobTrack feel like one cohesive product.

## The JobTrack Design Language

Take inspiration from modern productivity applications like Linear and Notion.

**Overall aesthetic:**
- Minimalistic and professional.
- Clean and visually sharp.
- Generous whitespace.
- Clear visual hierarchy.
- Subtle borders and refined surfaces.
- Consistent alignment and spacing.
- No unnecessary decoration.

**Color palette (defaults, override to match existing):**
- Background: very light neutral (`#FFFFFF` or `#F8FAFC`)
- Surface: white (`#FFFFFF`)
- Primary text: near-black (`#111827`)
- Secondary text: muted gray (`#6B7280`)
- Muted text: `#9CA3AF`
- Primary accent: indigo (`#4F46E5`)
- Borders: `#E5E7EB`
- Success: green (`#16A34A`)
- Warning: amber (`#D97706`)
- Error: red (`#DC2626`)

Use one primary accent color consistently. Avoid random color combinations.

**Spacing:** Follow an 8px grid. Use multiples of 4px or 8px for padding, gaps and margins.

**Radius:**
- Inputs and small elements: 8px
- Cards: 12px
- Modals: 16px
- Badges: fully rounded

**Shadows:** Subtle only. Prefer borders over heavy shadows. Avoid glows and excessive elevation.

**Typography:**
- Inter or Geist preferred.
- Clean and readable font hierarchy.
- Type scale: 12 / 14 / 16 / 20 / 24 / 32.
- Font weights: 400 body, 500 medium, 600 semibold headings.


## Tables

Tables should feel clean and professional.

- Use subtle row separators.
- Maintain consistent column spacing.
- Use clear and readable column headings.
- Add a subtle hover state.
- Avoid unnecessary vertical borders.
- Keep status badges visually consistent.
- Ensure tables remain usable on smaller screens.

## Forms and Modals

Forms should be intuitive and visually balanced.

- Labels should be clearly visible.
- Inputs should have consistent heights.
- Use subtle borders and focus states.
- Maintain consistent spacing between fields.
- Use clear placeholder text.
- Display validation and error states appropriately.
- Keep primary and secondary actions visually distinct.


## Icons: Lucide

Use Lucide icons for consistent and lightweight iconography.

Use icons purposefully. One icon per action or meaningful section is usually sufficient. Avoid sprinkling icons everywhere.

## Responsive Design

The UI should look polished across desktop, tablet and mobile screens.

- Maintain consistent spacing across screen sizes.
- Adapt layouts naturally to smaller screens.
- Keep buttons and inputs comfortable to interact with.
- Ensure tables remain usable on mobile.
- Avoid overcrowding and unnecessary content.

## Figma Design References

When the user provides a Figma design or screenshot:

- Treat it as the primary visual reference.
- Preserve the intended layout, typography, colors and spacing.
- Pay attention to small details such as alignment, borders, radii and component dimensions.
- Maintain visual consistency with the reference.
- Do not introduce additional design elements that are absent from the reference without a good reason.

## What to Avoid

- Generic dashboard designs.
- Unnecessary sidebar navigation.
- Additional pages or sections that the user has not requested.
- Unnecessary charts and graphs.
- Excessive gradients and shadows.
- Too many accent colors.
- Overly decorative components.
- Inconsistent spacing and typography.
- Unnecessary animations.
- Cluttered layouts and excessive information density.

## Handling Ambiguity

If the user asks for something under-specified, make reasonable design assumptions and briefly state them.

Do not ask unnecessary clarification questions.

Always prioritize the user's explicit design preferences and provided references over generic design recommendations.

## Core Principle

Keep JobTrack simple, minimalistic and professional.

Every UI element should have a clear purpose. Prioritize usability, consistency and visual quality over adding more components or features.