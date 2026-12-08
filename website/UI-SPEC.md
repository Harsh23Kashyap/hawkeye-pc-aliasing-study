# UI spec: Hawkeye and shared PCs

## Audience and job

A computer architecture reader, possibly the paper's author, who wants to know in under a minute what the paper showed, what we rebuilt, what we measured beyond it, and whether the numbers hold up. The page's job is to let that reader pick one saved simulator run, read its miss counts, compare it with the same trace at another alias level, and export the comparison with provenance.

## Visual direction

The research object is a cache set: 16 ways, each holding a line that is either still useful or dead. Hawkeye's whole idea is a per-PC label (cache-friendly or cache-averse) learned from what Belady's MIN would have done. Our study breaks the PC label on purpose by letting dead scan lines borrow the hot set's PCs. The page reads like a simulator printout on lab paper: plain warm paper, black ink, one blue pen for the thing being measured. Miss counts are set in a monospaced face with tabular figures, the way a simulator log prints them.

## Type pairing

- Headings: Seravek (macOS system), falling back to Gill Sans, then system sans. Weight 500, sizes from the 1.25 scale (40, 32, 25, 20).
- Text: Charter, falling back to Iowan Old Style, then Georgia. 17px base, line height 1.6.
- Figures and labels: Menlo, falling back to ui-monospace. Tabular figures.

## Palette with contrast

Declared in palette.json and checked by `prt contrast`. Light: ink #1b1d22 on paper #fbfaf7, muted #50555e, accent #0a3bff (ratio about 6.5 on paper), control border #8a857a, decorative rule #d9d4c8. Dark: ink #ecebe6 on #15171b, muted #a9adb5, accent #93a8ff. The accent marks the selected case and the mean line in the chart, plus links and the one action. Seed ticks use the muted ink. No gradients, no glows.

## Spacing

4px base, steps of 8, 16, 24, 32 and 48. Sections are separated by 48px and a hairline rule. Content column max 72rem, prose max 40rem.

## Layout archetype

Set-occupancy split. The first screen is two columns on wide screens: the left holds the question, what the paper showed, our finding with its denominator, the control result and one action; the right holds one saved example (seed 1000) as a short printout. Below sit the paper section, the study section with the one chart, the case bench (the one application view), then disclosures. Everything stacks to one column below 56rem or under enlarged text.

## Signature visualisation

The alias ladder: Hawkeye's gain over LRU on the vertical axis, the 5 alias levels on the horizontal axis, 8 seed ticks per level in muted ink, the mean joined by one accent line, and a labelled zero line for LRU. The selected case from the bench is ringed in the accent. Mean values are printed beside each level from claims.json.

## Control states

Selects and buttons are at least 44px tall, with a 3px focus outline in the text color. Buttons: hairline border, surface step on hover, no scale. Disabled play shows "Done" text rather than greying out. The play state is written in text (`playing`, `paused`, `done`).

## Motion

One user-started playback that steps the bench's alias level from 0 to 1.0 once, 700 ms per step, pausable, and paused when the tab is hidden. Under reduced motion the play button is hidden and the full ladder is already shown. No load animations.

## Copy tone

Plain and specific, sentence case, numbers with denominators, no exclamation marks. The result that differs from the paper sits in the study section under a heading that names the setting, framed as a difference in setup.

## References used

- Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent used for one meaning, no uppercase tracked labels, weights 400 and 500 only, one chart with muted marks and one highlight.
- /ui skill type and spacing scale: decided the 1.25 type ratio and the 8px spacing steps.
- Package standard, website section: decided the first-screen contents, the disclosure list and the export provenance fields.
- FINDINGS.md of this study: decided the chart (gain by alias level, per seed) and the bench fields (LRU, Hawkeye and no-PC misses, scan-friendly rate).
