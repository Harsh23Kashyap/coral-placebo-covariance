# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), the nine passes and references/signs.md. The direction (product, character, world, moments, signature) is in UI-SPEC.md.

## Screenshots opened

Three, the stage limit:

1. qa/screenshots/desktop-home.png from QA run 1 (1440 wide). Read in full; it drove the fixes below.
2. qa/screenshots/tablet-text-200.png from QA run 2 (768 wide, 200 percent text, 15,125 px tall). Readable at the viewer's scale: one column in reading order, no overlap, the comparison table inside its scroll region.
3. qa/screenshots/phone-text-250.png from QA run 2 (390 wide, 250 percent text, 33,642 px tall). Too tall to read at the viewer's scale, so whether it reads cleanly was not confirmed by eye. Instead it rests on the QA checks (no horizontal overflow, no text squeezed into a narrow column) and on a separate layout probe run in this stage on the same page at the same size (not part of the bundled QA): 0 overlapping text line boxes among 542, 0 clipped containers, page width 390 of 390. The same probe at 200 percent on the tablet: 0 overlaps among 268 boxes.

## Signs found and fixed

- Both contrast pickers cut their option text mid-phrase. Fix: each contrast now has a short name for the select (for example "Target against wrong-domain covariance"), and the full name stays on the chart rows.
- The four schematic step buttons wrapped into a row of three and an orphan. Fix: an even grid of equal-width buttons.
- The disabled Pause button read as plain text. Fix: a muted border, so it still reads as a control in its disabled state.
- The measured chart was thin, and the picked rows differed from the others only by color. Fix: taller strips, thicker intervals on the picked pair, and a surface step behind the picked rows. The chart now leads the comparison section.
- The saved comparison on the first screen had a small strip. Fix: a taller strip on that card.
- Copy: arm names ran into "against" with no space in the text a screen reader gets, the A and B row marks ran into the row names, and the copy mixed British and American spelling. Fix: spaces added; American spelling throughout ("color", "labeled") to match the paper's "re-coloring".
- Copy: one binary contrast ("..., not against the paper's printed one") removed and one semicolon rewritten as a plain clause.

## Signs checked and not present

Hue gradients, gradient text, glows, colored shadows, blobs, glass cards, emoji, sparkles, pill badges, uppercase tracked labels, weights above 500, italic emphasis, exclamation marks, hype words, greeting headlines, looping or bouncy motion, `transition-all`, hover scaling, rainbow or multi-accent charts, a second chart of the same size.

## Template check

With the product name swapped, the screen would not fit another study: the ellipse arm keys, the whiten and re-color schematic and the margin strip all come from this paper's method and this placebo test.

## QA

- Run 1: 37 passed, 3 failed. At 200 percent text, the two visually hidden status lines counted as squeezed text. At 250 percent, the chart's value column was wider than the phone, and the status lines, the arm names (broken by automatic hyphenation) and the evidence file paths (nested padding) were squeezed. Fixes: the load status is hidden once the data is in, the pair status is a visible line, container padding is in px so it does not grow with the text, and the value column wraps. The run 1 report is in qa/history/.
- Run 2, after the fixes above: 40 of 40 passed, including the export checker, the dark scheme axe run, reduced motion, the hidden-tab pause and Lighthouse on localhost (performance 100 and accessibility 100 on mobile and desktop, CLS 0).

## Not verified

The dark-scheme screenshot was not opened (axe passed on it). No screen reader session and no usability session with people were run.

Display note: claim texts render with a non-breaking hyphen (U+2011) between a number and "point", "trial" or "shift", so "3.0-point" stays on one line and reads as one number. data.json keeps every claims.json text exactly, and the projection check compares it.
