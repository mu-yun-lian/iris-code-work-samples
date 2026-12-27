# Six worked examples

All examples below are **synthetic**, created for this style guide. They do not describe a real product, customer, or benchmark. Each example shows the problem in the left column and a corrected version in the right column.

| # | Before (synthetic) | After (synthetic) | Why |
|---|---|---|---|
| 1 | “Our powerful synchronization engine seamlessly keeps your data fresh.” | “Run `sync --once` to copy new records. The command prints the number of records copied.” | Replaces unverifiable adjectives with an action and an observable result. |
| 2 | “To configure the webhook, it should be noted that a URL must be supplied and validation may be performed.” | “1. In **Settings → Webhooks**, select **Add**. 2. Enter the HTTPS URL. 3. Select **Save**. A green banner confirms the webhook is active.” | Turns a passive warning into ordered, testable steps. |
| 3 | “The API might return an error if something goes wrong.” | “If the request body exceeds 1 MB, the API returns `413` with `{"error":"payload_too_large"}`. Split the payload and retry.” | Names the condition, status code, response, and recovery. |
| 4 | “Users can easily export a report.” | “Select **Export** to download a CSV. The file contains one row per active account and excludes archived accounts.” | Defines the action, format, and scope; removes “easily.” |
| 5 | “We support many platforms, so just use your favorite one.” | “Tested on Ubuntu 24.04 and Windows 11 (2026-12-27). Not tested: macOS.” | States evidence and limits instead of implying universal support. |
| 6 | “Click here for the documentation.” | “See the [API reference](https://example.invalid/api) for request fields and limits.” | Link text names the destination and is meaningful out of context. |

## Teaching notes

1. **Outcome first.** Example 1 answers “What will happen when I run this?”
2. **Sequence matters.** Example 2 uses one action per step and puts confirmation immediately after the action.
3. **Errors are part of the task.** Example 3 includes the failure condition, the exact response, and the next move.
4. **Scope beats vagueness.** Example 4 states what the export includes and excludes.
5. **Evidence beats reassurance.** Example 5 tells the reader what was tested and what was not.
6. **Links carry meaning.** Example 6 can be understood without seeing the surrounding paragraph.

## Review drill

For each example, ask three questions:

- What can the reader do or verify immediately after reading this?
- Which word could a reviewer challenge as unverifiable?
- What would the reader need to know if the step fails?

If any answer is missing, revise before publishing. For a real product, replace the evidence date and test matrix with your own observed results; do not reuse these synthetic values as claims about a live system.
