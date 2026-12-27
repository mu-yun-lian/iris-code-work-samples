# Technical Documentation Style Guide — delivery README

## What is delivered

- `style-guide.pdf` — the two-page style guide.
- `style-guide.html` — editable source used to render the PDF.
- `examples.md` — six synthetic before/after examples with teaching notes.
- `checklist.md` — a six-section review checklist.
- `README.md` — this file: method, provenance, limitations, and verification steps.

## Method

I drafted the guide around one test: can a reader finish a task without guessing? That led to a fixed section order (outcome → prerequisites → steps → verify → failure → limits), sentence-level rules that replace adjectives with observable behavior, and a separate checklist so the guide stays readable. The six examples are original synthetic cases, each chosen to isolate one rule. The checklist is grouped by reader outcome, steps, evidence, language, code, and accessibility so a reviewer can run it in one pass.

## Provenance

The guide's general principles align with three public references, all checked on **2026-12-27**:

- Google developer documentation style guide — <https://developers.google.com/style>
- Microsoft Writing Style Guide — <https://learn.microsoft.com/style-guide/welcome/>
- Diátaxis documentation framework — <https://diataxis.fr/>
- WCAG 2.2 quick reference — <https://www.w3.org/WAI/WCAG22/quickref/>

No text from those sources is reproduced as original work. All six examples, the checklist wording, and the page design are original to this delivery.

## Limitations and unknowns

- This is a **working draft**, not a house style approved by an organization.
- The guide covers short technical documentation; it does not define legal, localization, or brand-voice policy.
- The examples are **synthetic** and use `example.invalid`; they are not claims about a real product.
- I did not benchmark comprehension or run a usability study. The checklist is a review aid, not a validated instrument.
- Accessibility guidance is a baseline reminder; it does not replace a WCAG audit.

## Verify the artifacts

1. Open `style-guide.pdf`; it should show exactly two A4 pages, page 1 and page 2 of 2.
2. Count the examples in `examples.md`: there are six numbered table rows and six teaching notes.
3. Count the checklist sections: A–F, six sections, with yes/no items.
4. Check every URL in this README returns a public page; all four were accessed on 2026-12-27.
5. Search the deliverables for “example.invalid” and “synthetic”; every example is marked synthetic.

## Re-render the PDF

Open `style-guide.html` in any modern browser and print to A4 with margins set to “Default” (or use the supplied page CSS). No server, fonts, or external assets are required beyond the system fonts Segoe UI and Consolas.
