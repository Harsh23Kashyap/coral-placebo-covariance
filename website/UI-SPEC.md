# UI spec: CORAL with a wrong domain's covariance

Written before any page code. Every number on the page comes from claims.json; the page never computes a new result.

## Audience and job

Readers who know domain adaptation, starting with the paper's authors. The page answers one question: does CORAL need the target domain's own covariance, or does any other covariance give most of the gain? The visitor should leave knowing what the paper showed, what we reproduced and how close it came, what the placebo test found, and where to check each number.

## Direction (Unslop five lines)

- Product: a one-page report of a reproduction and a placebo test of CORAL on the 12 Office-Caltech10 SURF shifts, with one comparison tool.
- Character: exact, calm, a little photographic.
- World: camera calibration. The four domains are four ways of photographing office objects (catalog shots, a DSLR, a webcam, Caltech images), and CORAL re-colors one camera's features with another's second-order statistics, the way a reference chart is used to correct a colour cast.
- Moments: the comparison strip in the application, where each contrast's interval sits against the registered 1.0-point margin; and the alignment schematic, which follows the paper's own covariance illustration (original, whitened, re-colored) and adds our placebo step.
- Signature: arm keys. Each arm has a small schematic covariance ellipse: the source shape for no adaptation, the target shape for CORAL, and a dashed wrong-domain shape for the placebo. The key sits beside every arm name and nowhere else.

## Type pairing

- Headings: Marion (macOS system serif), fallback Georgia, serif. Weight 400, size for hierarchy.
- Text and controls: Seravek, fallback "Gill Sans", system-ui, sans-serif. Weights 400 and 500.
- Figures: Menlo, fallback ui-monospace, with tabular figures.
- Scale (1.25): 13, 14, 16, 20, 25, 32, 40 px expressed in rem so 200 and 250 percent text scale with the root. Body line height 1.55, headings 1.15. Reading measure 68ch.

## Palette with contrast

Neutral ramp, cool grey with no tint on surfaces; the world shows only in the accent, a dusty violet taken from the blue-flower patch family of a colour reference chart and darkened for text.

| Role | Light | Dark |
| --- | --- | --- |
| Page | #f7f7f5 | #141517 |
| Raised surface | #ffffff | #1c1d20 |
| Primary text | #1d1f22 | #ececea |
| Secondary text | #464a51 | #c4c6ca |
| Muted text | #5b6069 | #a5a8ae |
| Accent (links, selection, the leading contrast) | #5f5275 | #bcb2d8 |
| Selected row background | #ebe8f1 | #2a2733 |
| Other intervals in the chart | #7d828b | #8f939b |
| Margin line | #464a51 | #c4c6ca |

Every text pair is declared in palette.json and checked with `python3 -m prt contrast` (4.5 to 1 for text, 3 to 1 for chart lines and controls). Hairline borders are the primary text colour at 10 percent and carry no meaning.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Heading margin above 48, below 8. Cards pad 24, compact panels 16, page edges 24 (phone 16). Controls at least 44px tall. Radii: controls 8, panels 12.

## Layout archetype

Calibration sheet split. First screen: the question, the paper's Table 1 averages and our result with its denominator on the left; on the right one saved comparison drawn on a reference strip (target covariance against a wrong domain's covariance, 240 trials). One primary action (open the comparison) and one secondary (download the saved comparison). Below: the paper; our reproduction; our extension; the comparison tool; checks; then disclosures for methods and limits, evidence and sources. On phones everything stacks in reading order.

## Signature visualisation from the research object

A forest strip, the one measured chart. Each row is one contrast from the 240-trial evaluation run: a horizontal interval with a mark at the estimate, a solid line at no difference and a dashed line at the registered 1.0-point margin. The selected pair carries the accent; other rows are neutral. Labels and values are HTML beside the strip, so they reflow at 250 percent text; the SVG draws only lines.

## Control states

- Select (contrast A, contrast B): idle, hover (border to secondary text), focus (3px accent ring), changed (strip rows and table update; a polite live region announces the pair).
- Buttons (Play, Pause, Swap, Download): idle, hover (surface step), focus ring, pressed (scale 0.98), disabled (Pause while not playing).
- Loading: status line with aria-busy. Error: an explained message with Retry.
- Storage: the chosen pair is saved under one key named after the method; denied or corrupt storage falls back to the default pair.

## Motion

One user-started schematic playback of four steps (source, whitened, re-colored with the target, re-colored with a wrong domain), 1.4 s per step, finite, pausable, paused when the tab is hidden. Only transform and opacity transition, 240 ms ease-out. Under reduced motion the Play and Pause buttons are hidden and all four steps are shown side by side. No entrance animation.

## Copy tone

Plain, specific, sentence case, no exclamation marks, no hype. Every number carries its denominator or setting. Headings name the setting of the claims under them (the paper's Table 1, our linear SVM reproduction, the RBF development slice, the 240-trial extension). The setup difference behind the smaller CORAL gain sits in the reproduction and extension sections, framed as a difference in setup, not on the first screen.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): quiet chrome with one rich moment, one accent, sentence case, no glow or gradient; the audit list in UNSLOP_REVIEW.md.
2. The paper's covariance illustration (original domains, source decorrelation, target re-correlation): the alignment schematic and the ellipse arm keys follow its three panels; our placebo step is added and labelled as ours.
3. Forest plots with an equivalence margin, as used in clinical trial reports: intervals against a dashed margin line, so a tie reads at a glance.
4. A colour reference chart for camera calibration: the calibration-sheet archetype and the dusty violet accent.
5. The /ui skill type and spacing scales: the 1.25 type ratio, the 4px spacing steps, visible focus and the 68ch measure.
