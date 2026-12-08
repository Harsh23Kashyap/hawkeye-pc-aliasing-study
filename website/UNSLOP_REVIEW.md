# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) on 2026-12-06, from three QA screenshots: desktop home, tablet at 200% text and phone at 250% text.

## Signs found and fixed

- Chart: the -0.032 mean label sat on the dashed LRU line and was hard to read. Labels for means near or below zero now sit below the point.
- Type: at 250% text on a phone, third-level headings came out smaller than body text because of a viewport cap. The cap was raised so headings stay larger than body.
- Enlarged text: at 250% the first heading overflowed the phone width (page 463 px wide on a 390 px viewport). Heading sizes and side padding now cap against the viewport; QA overflow and narrow-column checks pass.
- Layout shift: the footer jumped when results loaded (Lighthouse CLS 0.25 on mobile). The main column now reserves the viewport height; CLS is under 0.05.

## Signs checked and not present

- No gradients, glows, blurred blobs or glass cards. One accent (#0a3bff) used for the mean line, the selected ring, links and the one action.
- No uppercase tracked labels, no italic emphasis, heading weight 500, figures in one monospaced tabular format.
- No emoji, badges, pills or sparkles. The mark is a flat four-bar glyph for a cache set.
- One chart with one series in the accent and neutral seed ticks. No stat cards.
- No hype words or exclamation marks in the copy. Headings name their own setting.

## Kept on purpose

- The "Saved results loaded" status line stays visible after load; hiding it visually tripped the enlarged-text column check.
- Seed ticks overlap each other at most alias levels, because the 8 seeds lie within a few thousandths. That spread is the result, so the ticks were not jittered.
