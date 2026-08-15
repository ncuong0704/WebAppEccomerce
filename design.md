# Design — Fashion Shop

A locked design system for this Django e-commerce app. Every page redesign reads this file before emitting code.

## Genre
editorial (cool fashion — not warm cream / terracotta)

## Macrostructure family
- Marketing pages (home): full-bleed hero + product lookbook grid (F6)
- App pages (catalog, cart, checkout, auth, orders): index-first / form-led, same tokens
- Content pages: n/a

## Theme
Cool bone paper, charcoal ink, deep forest accent. Tokens live in `shop/static/shop/css/hallmark.css`.

- `--color-paper`   oklch(97.5% 0.008 250)
- `--color-paper-2` oklch(94% 0.012 250)
- `--color-ink`     oklch(18% 0.02 250)
- `--color-ink-2`   oklch(45% 0.02 250)
- `--color-rule`    oklch(88% 0.01 250)
- `--color-accent`  oklch(38% 0.07 155)
- `--color-focus`   oklch(45% 0.12 155)

## Typography
- Display: Fraunces (serif), weight 500–600, style normal
- Body: Manrope, weight 400–600
- Mono: IBM Plex Mono, weight 400
- Display tracking: -0.02em
- Type scale anchor: `--text-display` = clamp(2.5rem, 6vw, 4.5rem)

## Spacing
4-point named scale in CSS tokens (`--space-xs` … `--space-3xl`).

## Motion
- Easings: `--ease-out: cubic-bezier(0.22, 1, 0.36, 1)`
- Reveal: fade + slight translateY on hero only
- Reduced-motion: opacity-only, ≤ 150ms

## Microinteractions stance
- Silent success (Django messages, no confetti)
- Hover image scale ≤ 1.02
- Focus-visible 2px accent ring

## CTA voice
- Primary: solid accent fill, 0 radius, uppercase tracking, Manrope 600
- Secondary: hairline border, transparent fill

## What pages MUST share
- Wordmark "Fashion Shop"
- Accent ≤ 5% of viewport
- Fraunces + Manrope + IBM Plex Mono
- CTA voice and spacing tokens

## What pages MAY differ on
- Home may use full-bleed hero enrichment (real photography)
- Catalog / detail use F6 product grid rhythm
- Forms stay quiet and functional

## Hallmark stamp
/* Hallmark · redesign · genre: editorial · theme: cool-atelier · macro: F6 lookbook */
