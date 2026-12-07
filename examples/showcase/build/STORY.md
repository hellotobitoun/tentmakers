# Story: keep the bake times in one file

Date: 2026-12-07
Project: Corner Bakery (made up)
Branch: example

## As / I want / so that
As the baker, I want today's times and the Saturday line kept in one file, so the page and the post cannot disagree.

## What happens today
`examples/corner-bakery/index.html` does not list a bake time. The lines that do exist are in `examples/corner-bakery/studio/brand/voice.md`: "Sourdough out at 7. Rye at 9." and "Pre-order by Thursday for Saturday."

## What changes
`bake.js` holds those lines. `boardLines` returns them in chalkboard order. `test_bake.js` checks each one.

## Not in this story
- A pre-order form, payment, or a saved order.
- Prices. None are written on the board in the studio files.
- A second copy of the times in the design page or the launch post. Those pieces quote the same words. They do not read this file.

## Acceptance criteria
1. Criterion: the first line is exactly `Sourdough out at 7.`
   Test: `test_bake.js` asserts `lines[0]`.
2. Criterion: the second line is exactly `Rye out at 9.`
   Test: `test_bake.js` asserts `lines[1]`.
3. Criterion: the Saturday line is exactly `Pre-order by Thursday for Saturday.`
   Test: `test_bake.js` asserts `lines[2]`.

## QA
From `examples/showcase/build/`, run `node test_bake.js`. It prints the three lines and exits 0.
