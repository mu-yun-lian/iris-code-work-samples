# Documentation review checklist

Use this checklist on a single page or pull request. Each row is a yes/no check; “not applicable” must be stated, not silently skipped. The checklist is deliberately short enough to run in one review pass.

## A. Reader and outcome

- [ ] The title names the task or object, and the first two lines state what the reader can do.
- [ ] The intended reader and required prior knowledge are explicit.
- [ ] Background appears after the shortest working path, or is linked separately.
- [ ] The scope says what is covered and what is not.

## B. Steps and verification

- [ ] One action per numbered step; every command is copy-pasteable after substituting placeholders.
- [ ] Prerequisites list required versions, credentials, permissions, and cost.
- [ ] Each significant step shows an expected result or a verification command.
- [ ] A failure path names the observable error and the recovery action.
- [ ] Destructive or irreversible steps are labeled before the action.

## C. Claims and evidence

- [ ] Volatile facts (limits, dates, prices, API behavior) carry a source and a checked date.
- [ ] Synthetic examples are labeled synthetic; no invented benchmark or success rate is present.
- [ ] Assumptions, untested platforms, and unknowns are stated explicitly.
- [ ] Any calculation shows inputs and a way to re-check it.

## D. Language and structure

- [ ] Second person, present tense, active voice; no marketing adjectives standing in for behavior.
- [ ] One term per concept; product names and code identifiers use exact casing.
- [ ] Headings are descriptive and sentence case; list markers match sequence versus set.
- [ ] Link text names the destination; no “click here”.
- [ ] Paragraphs are short; the document can be skimmed by headings and bold text.

## E. Code and data

- [ ] Code blocks have a language tag and use angle-bracket placeholders.
- [ ] No secrets, tokens, personal data, or customer identifiers appear in examples.
- [ ] API examples show request, response, and one verification step.
- [ ] Long outputs are trimmed to the fields that prove success.

## F. Accessibility

- [ ] Images have useful alt text; decorative images are marked as such.
- [ ] Meaning is not carried by color, shape, or position alone.
- [ ] Heading levels are hierarchical; tables have header rows.
- [ ] Instructions work with keyboard-only navigation and screen readers.
- [ ] WCAG 2.2 baseline checks (text alternatives, sequence, labels, contrast) have been considered.

## Sign-off

- Reviewer:
- Date:
- Item or version reviewed:
- Open questions (must be resolved or explicitly accepted):
