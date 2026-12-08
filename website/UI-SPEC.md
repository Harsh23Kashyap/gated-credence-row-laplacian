# UI spec: gated consensus, row-normalized check

## Audience and job
A network-science reader, possibly one of the paper's authors, who wants to know in under a minute whether the E/F sign reversal in Fig. 3(a) survives a change of Laplacian, and then wants to pick one realization, see its numbers and take them away.

## Visual direction
The research object is a gate: each tie is admitted or blocked by a trust-distrust test, and the long-run belief b* is read off once the network settles. The page borrows from a relay operator's log sheet: warm paper, ruled lines, one red lamp colour for the row-normalized arm (our run) and hollow ink rings for the paper's unnormalized arm. Nothing glows; the red appears only where the row-normalized arm is meant.

## Type pairing
Rockwell (fallback Roboto Slab, Georgia) for headings at weight 400, Avenir Next (fallback Segoe UI, system sans) for text, Menlo (fallback ui-monospace) for every figure and table number, with tabular figures.

## Palette with contrast
Light: paper #f7f4ec, ink #1d1b18, muted #5a554c, panel #ece6d8, red lamp #c00830, rule #857f73. Dark: #16140f, #ece7dc, #b3ac9e, panel #24211a, lamp #ff8a92, rule #8f897d. Every text pair is at least 4.5:1 and every rule and control border at least 3:1; pairs are listed in palette.json and checked by QA.

## Spacing
4px base; steps 4, 8, 12, 16, 24, 32, 48. Sections 48 apart, items in a group 8 to 12 apart. Reading measure 68ch.

## Layout archetype
Relay-log split. First screen: question and the paper's result on the left, our measured result with its denominator and the control on the right, then one saved example (realization 100 in F) and one action (open the log). Below: the relay strip chart, the application (one view), then disclosures for the paper, the extension, the reproduction, methods and limits, evidence, sources and licenses.

## Signature visualisation
Zero-line relay strip: one row per evaluation realization (ids 100 to 109). Each row has a zero line; the E Delta sits to the right, the F Delta to the left. The row-normalized value is a filled red dot, the unnormalized value a hollow ring. One measured chart, drawn as inline SVG from data.json, with a text table fallback in the same disclosure.

## Control states
Buttons and selects: 44px minimum, 1px rule border, 3px focus ring in ink. Pressed state for the selected realization and point uses aria-pressed and a filled panel, not colour alone. Disabled export never happens: a selection always exists.

## Motion
One finite, user-started walk across the six p_s levels in the evidence table (0.05 to 1), 700 ms a step, with Pause and Reset. It stops on a hidden tab. Under reduced motion the Play button is hidden and the full table is shown.

## Copy tone
Plain and specific: numbers with denominators, settings named in every heading, no praise words. The paper half and our half are labelled as such.

## References used
- A railway telegraph train register (ruled columns, one red ink): the ruled log and the single red lamp colour.
- Fig. 3(a) of the paper itself: E above zero and F below zero, so the strip keeps that sign convention.
- Tufte's dot-dash plots: dots on a rule instead of bars, so ten realizations fit in one compact chart.
- Edward Tufte's small multiples idea, applied once: the same row shape for every realization so differences read as position.
