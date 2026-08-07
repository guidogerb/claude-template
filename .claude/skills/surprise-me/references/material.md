# The material

A reminder of range, because the reflex when avoiding libraries is to reach for the plainest
thing that works. Check support before shipping any of it.

## CSS that replaces a library

| Instead of | Platform |
|---|---|
| A layout framework | Grid with named areas, subgrid, container queries |
| A scroll library | `animation-timeline: scroll()` / `view()`, `scroll-snap` |
| A carousel | Scroll snap plus `::scroll-button()` where supported |
| A tooltip/menu library | Popover attribute, anchor positioning |
| A modal library | `<dialog>` — focus trap and inert are free |
| A theming system | `light-dark()`, `color-mix()`, relative colour syntax, `@property` |
| A transition library | View Transitions, `@starting-style`, `transition-behavior: allow-discrete` |
| An accordion | `<details>` with `::details-content`, `interpolate-size` |
| A masonry hack | Grid `masonry` where available, columns as fallback |

Typography carries more than any of these: `text-wrap: balance` on headings, `pretty` on
body, real optical sizing, variable-font axes animated rather than swapped, `ch`-based
measure.

## Platform APIs

Navigation API with History fallback, IntersectionObserver, ResizeObserver, Web Animations,
Custom Elements, Constructable stylesheets, `content-visibility`. Web Components are the
sanctioned encapsulation — the ARIA APG pattern for each is not optional.

## Progressive enhancement is the shape

Everything above sits on top of HTML that already works. `@supports` in, never polyfill in.
An effect that leaves a blank region on an older phone has failed.

## Reduced motion

Design the reduced-motion variant as its own composition rather than as an off switch.
Opacity and colour still work when transforms are removed; a design whose reduced version
is simply static usually had motion doing structural work it should not have been doing.

## What to avoid

Canvas-rendered text or effects. Scroll-jacking. Anything that hides a focus ring. Animated
`height` where `interpolate-size` and `calc-size()` exist. Colour as the sole carrier of
meaning. The default palette — if the accent is indigo-500, choose again.
