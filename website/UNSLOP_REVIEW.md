# Unslop review

Checklist: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, every group. Screenshots opened: 3 of 13 (desktop-home, phone-text-250, tablet-text-200).

## Signs found and fixed
- Type, numbers in mixed formats: the application printed negatives with a Unicode minus while the claim text uses a hyphen-minus. Fixed: one format, hyphen-minus, tabular figures.
- Copy and layout: the reproduction disclosure label rendered as "Fig.3(a)" on desktop and split into three flex items at 250% text, because the summary was a flex row holding inline spans. Fixed: plain text label, summary back to a list item.
- Type, automatic hyphenation broke words such as "realizations" and "affiliated" mid-line. Fixed: manual hyphenation for paragraphs and list items.

## Signs checked and absent
- Surfaces and color: no gradients, glows, blobs or glass. One accent (lamp red #c00830) used for the row-normalized marks, the finding rule and the two actions.
- Type: headings at weight 400, no uppercase tracked labels, no italic emphasis.
- Icons: none, no emoji.
- Spacing: steps from the 4px scale, one padding for the saved-example panel.
- Copy: no greeting, no exclamation marks, no hype words; buttons have no trailing periods.
- Components: one measured chart with two series (filled dot and hollow ring), muted rules and mono labels; no badges or pills.
- Hero: asymmetric split, one primary action, no social proof, no floating visuals.
- Motion: one finite, user-started walk over six rows; hidden under reduced motion; no hover scale on cards.
- Template look: warm paper ramp and slab headings chosen for the log-sheet direction, not a default grey page.

## QA
Full QA run 1: 34 of 39 passed (phone 250% overflow and squeeze, export checker, Lighthouse CLS on mobile and desktop). Run 2 after fixes: 38 of 39 (phone 250% page width from tables in closed disclosures). Final run after the overflow and Unslop fixes: 39 of 39 passed. Earlier reports are in qa/history/.
