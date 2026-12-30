# Check the result

| Question | First pass | After row 5 | Why |
|---|---:|---:|---|
| How many failures did the sample report? | 1 | 1 | Rows 1 and 2 describe the same outage. Row 3 updates it. |
| How many still lack confirmation of a repair? | 1 | 0 | Row 3 gives a plan. Row 5 confirms the repair. |
| How many separate worries? | 1 | 1 | Row 4 asks about a different lift. Nobody reports that it failed. |

Replaying row 5 should leave all 3 answers unchanged. The repeated text in `context` explains replies and adds no evidence of its own.

**One more check.** In a fresh copy, replace the text in row 5 with `Repair rescheduled for 2 pm.` and repeat both steps. The sample now has 1 failure still awaiting confirmation. The scheduled time tells you nothing about when the repair actually happened.
