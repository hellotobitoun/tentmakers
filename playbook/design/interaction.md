# Interaction: how controls and screens move

For product screens: web apps, sites and app prototypes. `MOTION.md` holds the numbers for films and big moments; this page is for the small motion people meet dozens of times a day. Read it at `roles/design.md` step 5 for any screen that moves, and run its audit (section 5) before the gate.

The project's own rules come first. If `studio/brand/look.md` says something must not move, it does not move.

The values below are starting values drawn from public design systems (sources at the end). A project may change them once, in its own tokens, and then every screen uses its tokens.

## 1. Duration and easing tokens

**The rule:** motion speaks one language. A small named set of times and curves, used by name. No `transition: all 0.3s ease` typed by hand, no browser default curve.

**What decides the time:** the size of the change and how often it happens.
- Feedback (press, hover, toggle): about 100 ms.
- Frequent moves (tabs, sort, small fades): 150 ms or less. Things people do many times a day stay short.
- Panels, expanding rows, a menu: 200 to 300 ms.
- A modal or sheet arriving: about 300 ms. 400 ms only for a big move on a large screen. 500 ms starts to feel like a drag.
- Leaving is faster than arriving: an exit is 40 to 50% shorter than its entrance (`MOTION.md` section 2).

**What decides the curve:** where the thing is going.
- Arriving: starts fast and slows to a stop.
- Leaving: starts slow and speeds away.
- Moving from one place on screen to another: slow, fast, slow.

**Starting tokens** (CSS; the same names work in any stack):
```css
:root {
  --dur-feedback: 100ms;   /* press, hover, toggle */
  --dur-quick: 150ms;      /* tabs, sort, small fades */
  --dur-panel: 250ms;      /* expand, menus, popovers */
  --dur-sheet: 300ms;      /* modals and sheets arriving */
  --dur-panel-out: 140ms;  /* panels and menus closing */
  --dur-exit: 160ms;       /* modals and sheets leaving */
  --ease-in: cubic-bezier(0.16, 1, 0.3, 1);     /* arriving */
  --ease-out: cubic-bezier(0.7, 0, 0.84, 0);    /* leaving */
  --ease-move: cubic-bezier(0.65, 0, 0.35, 1);  /* place to place */
}
@media (prefers-reduced-motion: reduce) {
  :root { --dur-panel: 0ms; --dur-panel-out: 0ms; --dur-sheet: 0ms; --dur-exit: 0ms; }
}
```
Under reduced motion, nothing slides, scales or grows. A short fade (`--dur-quick` on `opacity` only) may stay.

**Leave out:** expressive, bouncy curves on everyday controls. Save an overshoot for one rare moment the brief names (springs and their numbers are in `MOTION.md` section 2).

## 2. Press and hover feedback

**The rule:** every control answers within 0.1 second, quietly. The person should feel the press, not watch an animation.

- **Press:** a slight shrink and a light layer. `transform: scale(0.97)` on `:active`, in `--dur-feedback`. Rows and large cards take the layer only, no scale.
- **Hover:** a light layer of the text colour over the control, not a new colour. Hover about 8% opacity, press and focus about 12%.
- **Hover only where hover exists.** Wrap hover styles in `@media (hover: hover)`, so a tap on a phone does not leave a control stuck in its hover state.
- **Focus is always visible** and never only a colour change: a clear outline with 3:1 contrast.
- **Never the only signal.** If pressing changes a state (saved, selected), the state shows in words or a mark too.
- **Cheap to draw.** Animate `transform` and `opacity` only.

```css
/* --focus and --btn-bg are the project's own colour tokens */
.btn { transition: transform var(--dur-feedback) var(--ease-in), background-color var(--dur-feedback) linear; }
.btn:active { transform: scale(0.97); }
@media (hover: hover) { .btn:hover { background-color: color-mix(in srgb, currentColor 8%, var(--btn-bg)); } }
.btn:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .btn:active { transform: none; } }
```

**Leave out:** glows, ripples that spread across the page, colour shifts on every hover, lifting cards on hover in a dense list.

## 3. Expand and collapse

**The rule:** opening feels deliberate and never makes anyone wait. Focus stays where the person is.

- **Use the platform first.** `<details>` and `<summary>` give keyboard, screen reader and open state for free. A custom accordion needs `aria-expanded` on its button and `aria-controls` pointing at the panel.
- **Open slower than close:** `--dur-panel` with `--ease-in` to open, `--dur-panel-out` with `--ease-out` to close.
- **Animating height:** the reliable way across browsers is a grid row from `0fr` to `1fr`:
  ```css
  .panel { display: grid; grid-template-rows: 0fr; transition: grid-template-rows var(--dur-panel-out) var(--ease-out); }
  .panel[data-open="true"] { grid-template-rows: 1fr; transition: grid-template-rows var(--dur-panel) var(--ease-in); }
  .panel > .inner { overflow: hidden; }
  ```
  Newer browsers can animate to `height: auto` with `interpolate-size: allow-keywords` on `:root`. Treat that as an extra: browsers without it simply open at once.
- **Height moves are layout moves,** so keep them short and on small areas. Never animate the height of a whole page.
- **Do not block:** a second click while opening reverses it; typing and scrolling work during the move.
- **Focus:** opening never moves focus by itself. Content inside a closed panel is not focusable (`hidden`, `inert` or `display: none` after the close).
- **Remember** what was open if the person will come back to it, as good accordions do.
- **Reduced motion:** opens at once.

**Leave out:** content that slides in from the side when it simply opens below; scrolling the page on open unless the panel would land off screen.

## 4. Loading and progress

**The rule:** the wait shapes the indicator. Most waits need none.

| Wait | Show |
|---|---|
| Under 0.1 s | the result, plus the press state |
| Under about 1 s | nothing extra; then the result, or a still word ("Saved") |
| A full page or section, 1 to 10 s | a static skeleton in the real layout |
| One part of a page, 1 to 10 s | a small indicator inside that part only |
| One action past 1 s (Save on a slow link) | the button says what it is doing ("Saving") and is disabled until done |
| Over 10 s | real progress: "2 of 3 accounts", a bar that moves when a real step finishes, and a way to cancel |

- **Skeletons mirror the real layout:** the same blocks at the same sizes in the same places, so nothing jumps when content arrives. A skeleton that is only the frame (a header and a grey page) does not count.
- **Static by default.** Shimmer and pulse distract, and anything that moves on its own for more than five seconds beside other content needs a way to stop it. If a pulse is used, it stops under reduced motion.
- **Reserve the space.** Images and late content have their size set before they load (`width`, `height` or `aspect-ratio`). The page does not move when data arrives.
- **Tell assistive tech:** `aria-busy="true"` on the area loading, and a `role="status"` line that says what is loading.
- **Never invent progress.** No fake percentages, no bar that crawls on a timer.
- **A skeleton does not replace speed.** If a page takes three seconds, the first fix is the three seconds.

**Leave out:** spinners everywhere, a full-page spinner for one card, blocking the whole screen for a background save.

## 5. Motion audit

Ask every moving thing on every screen these questions before the gate. A "no" means change it or remove it.

1. Can you name the action it answers (a tap, a load, an arrival) or the place it shows something came from or went? If not, it is decoration.
2. Is it the only thing moving inside the same card, panel or bar at that moment?
3. Does it stop by itself, with no loop, pulse or shimmer that runs past five seconds?
4. Does it use a named token for its time and curve, with nothing typed by hand?
5. Is it 150 ms or less if people do it many times a day?
6. Does leaving take less time than arriving?
7. Can the person keep working while it runs (click again, type, go back)?
8. Does focus land in the right place at once, and stay off anything hidden?
9. Are text and numbers in their final place and at their true value on the first frame? (No sliding text, no count-up figures.)
10. With reduced motion on, does nothing slide, scale or grow, and does the screen still read and work the same?
11. Does it move only `transform` or `opacity`, or if not, is the area small and the move short?
12. Nothing flashes more than three times in one second.

`tools/css-audit.py` checks 4, 11 and part of 10 in the CSS; the rest are checked by looking, with the page open.

## Sources

Read on 6 Dec 2026 and summarised here in our own words.
- Material Design 3 motion and state tokens, in code: https://github.com/material-components/material-web/tree/main/tokens
- Apple Human Interface Guidelines, Motion: https://developer.apple.com/design/human-interface-guidelines/motion
- IBM Carbon, Motion: https://carbondesignsystem.com/elements/motion/overview/
- Atlassian Design, Motion: https://atlassian.design/foundations/motion
- Shopify Polaris motion tokens: https://github.com/Shopify/polaris/blob/main/polaris-tokens/src/themes/base/motion.ts
- GOV.UK Design System, Accordion: https://design-system.service.gov.uk/components/accordion/
- WCAG 2.2: 2.3.3 Animation from Interactions, 2.2.2 Pause, Stop, Hide: https://www.w3.org/WAI/WCAG22/Understanding/
- MDN: `prefers-reduced-motion`, `hover`, `::details-content`: https://developer.mozilla.org/
- Chrome for Developers, animate to height auto: https://developer.chrome.com/docs/css-ui/animate-to-height-auto
- web.dev, animations guide and motion accessibility: https://web.dev/articles/animations-guide, https://web.dev/learn/accessibility/motion
- Nielsen Norman Group: response time limits, progress indicators, skeleton screens, animation duration: https://www.nngroup.com/articles/
