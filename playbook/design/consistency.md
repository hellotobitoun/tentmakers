# Consistency: type, space, parts and colour

How to make every screen look like it came from one designer. Use it two ways: as the system to build from (sections 1 to 4), and as the pass before anything ships (section 5). Read it at `roles/design.md` step 5, and run section 5 before the gate.

The project's `studio/brand/look.md` sets the fonts, colours and any scale it already has. This page never replaces them; it says how to apply them evenly. Where the look file has no scale yet, propose one from this page in a conflict table and wait for the owner.

## 1. Type scale

**The rule:** a few named text roles, each with one size, line height and weight, used by name. Hierarchy comes from size, weight and colour together, not size alone.

- **Roles, not sizes.** Name the jobs: display (rare, marketing only), page title, section title, body, label, caption. Five or six roles cover a product.
- **One ratio.** Each step is the one below times the same ratio. About 1.2 suits dense product screens; about 1.25 to 1.333 suits marketing pages. Round to whole pixels.
- **Product screens stay compact.** Big display sizes belong on marketing pages. In an app, the page title is the largest thing most of the time.
- **At most one display-size element per screen.** An oversized hero headline is the most common template tell; if the hero text wraps to four lines on a phone, it is too big.
- **Line height falls as size grows:** about 1.5 for body, about 1.2 for large headings.
- **Body text is 16 px or more on phones,** lines 45 to 75 characters on wide screens.

Starting tokens for a product screen (ratio 1.2 from 16 px):
```css
:root {
  --t-small: 13px;   /* captions and labels; labels take a heavier weight */
  --t-body: 16px; --t-section: 19px; --t-title: 23px; --t-headline: 28px; --t-display: 33px;
  --lh-body: 1.5; --lh-heading: 1.2;
}
```

**Leave out:** a new size for one element, sizes that change at every breakpoint on product screens, weights below 400 for body text.

## 2. Spacing rhythm

**The rule:** one spacing scale, used by name, with small steps inside parts and large steps between sections. Related things sit closer than unrelated things.

- **A 4 px base:** 4, 8, 12, 16, 24, 32, 48, 64, 96. Every margin, padding and gap is one of these.
- **Inside a part:** 4 to 16. **Inside a card:** 12 to 24. **Between sections:** 32 and up.
- **The proximity test:** the gap between two cards must be clearly larger than the padding inside them. When the gap equals the padding, the eye cannot tell what belongs together, and the page reads as a pile of stacked boxes.
- **Let the container own the gap.** Use `gap` on the parent (flex or grid) and keep outer margins off the parts themselves, so a part looks right wherever it is placed.
- **Two stacking gaps per page at most:** one between sections, one between cards in a section.
- **Fewer boxes.** Not everything needs a card. Group with space and a heading first; add a border or background only when space alone cannot carry the grouping.

```css
:root { --s-1: 4px; --s-2: 8px; --s-3: 12px; --s-4: 16px; --s-5: 24px; --s-6: 32px; --s-7: 48px; --s-8: 64px; --s-9: 96px; }
.section-stack { display: grid; gap: var(--s-7); }
.card-stack { display: grid; gap: var(--s-5); }
.card { padding: var(--s-4); }
```

## 3. Component consistency

**The rule:** one language per kind of part. One button family, one field style, one card.

- **Buttons:** one primary per screen, the rest secondary or plain. One height (44 px or more), one corner, one type role. Labels 1 to 3 words, saying what happens.
- **Fields:** look like fields; a visible label above each one (never a placeholder as the only label); the same height as buttons; widths that fit what goes in; units such as "£" outside the input and named in the label. A field whose only edge is a fill needs 3:1 contrast against what is around it.
- **Cards:** one card. If two places need different cards, that is a decision written in the brief, not a second card that drifted.
- **Corners:** a shape scale of three or four sizes, each with a job (for example small for fields and buttons, medium for cards, full for pills).
- **Shadows:** one or two, from tokens. A shadow means "this floats"; most cards on a page do not float.
- **Icons:** one set, one stroke width, one size per role. Never emoji as icons.
- **States:** every part has its default, hover, pressed, focus, disabled and error looks, drawn once and reused (`interaction.md` section 2).

**The check:** list every button, field, card, corner and shadow value in use. More than one of a kind needs a reason.

## 4. Colour and contrast

**The rule:** a restrained palette defined up front. A set of greys, one accent, and status colours with one job each. No colour made on the spot.

- **Tokens only.** Every colour in the parts comes from a named token. A raw hex value outside the token block is a bug.
- **Few greys, each with a job:** text, secondary text, lines, background, raised background. Muddy, near-identical greys get merged.
- **One accent,** spent on the one thing to do on a screen. Not on headings, not on decoration.
- **Status colours keep one job each** (error, warning, success) and never carry meaning alone: pair them with a word or a mark.
- **Contrast, measured** (`tools/contrast.py`):
  - text 4.5:1; large text (24 px, or 19 px bold) 3:1;
  - control edges, focus rings and meaningful icons 3:1;
  - secondary and placeholder text too, not only body text;
  - text on photos, against the lightest part behind it.
- **Dark mode is its own theme,** tested on its own: no pure white on pure black, the same token names, `color-scheme` set.

## 5. Pre-ship slop pass

Run before every release, by an agent, with the page open at 390 and 1440 wide. Each line is yes or no. Start with `python3 <plugin>/tools/css-audit.py <css files>`, which answers the lines marked (audit).

**Type**
1. Every font size is a type token (audit: raw `font-size` values).
2. At most one display-size element per screen, and no hero heading wraps past three lines at 390 wide.
3. A page title is larger than its section titles, and body text is 16 px or more on phones.

**Space**
4. Every margin, padding and gap is on the spacing scale (audit: values off the 4 px grid or off the spacing scale).
5. The gap between sections is larger than the padding inside a card.
6. Stacked items use only two gap tokens: one between sections and one between cards (name both in the brief).

**Parts**
7. One primary button per screen; all buttons and fields share one height.
8. No second card, corner or shadow without a written reason (audit: distinct `border-radius` and `box-shadow` values).
9. Every tap target is 44 px or more.
10. No emoji used as icons; one icon set.

**Colour**
11. No colour value outside the token block (audit: raw colours outside `:root`).
12. All text passes contrast in every theme, measured.
13. The accent appears only on the one main action per screen and on elements the brief names as highlights; status colours only on status.

**Words** (also `CHECKS.md` section 3)
14. No placeholder copy, hype words or em dashes (`tools/scan.py`).
15. Every headline and button names something specific to this project (a product, a number, an action). Fails on lines that would fit any site, such as "Empower your journey".

Every "no" is fixed, or kept with a written reason in the report.

## Sources

Read on 6 Dec 2026 and summarised here in our own words.
- Material 3, type scale and shape tokens: https://m3.material.io/styles/typography/type-scale-tokens, https://material-web.dev/theming/shape
- IBM Carbon, type sets and spacing: https://carbondesignsystem.com/elements/typography/type-sets/, https://carbondesignsystem.com/elements/spacing/overview/
- Every Layout, modular scale: https://every-layout.dev/rudiments/modular-scale/
- Utopia, fluid type scales: https://utopia.fyi/blog/designing-with-fluid-type-scales/
- Apple Human Interface Guidelines, Typography: https://developer.apple.com/design/human-interface-guidelines/typography
- Atlassian Design, Spacing: https://atlassian.design/foundations/spacing
- GOV.UK Design System, spacing, button and text input: https://design-system.service.gov.uk/
- WCAG 2.2: 1.4.3 Contrast (Minimum), 1.4.11 Non-text Contrast: https://www.w3.org/WAI/WCAG22/Understanding/
- APCA, as a second opinion only: https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell
- Refactoring UI, building a colour palette: https://www.refactoringui.com/previews/building-your-color-palette
- web.dev, `prefers-color-scheme`: https://web.dev/articles/prefers-color-scheme
