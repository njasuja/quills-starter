# How many times did the lift break down?

Try the 2 analysis skills with 5 short test inputs. They represent no real posts, people or incidents. You can check the result by hand. No social account, API key or live search is needed.

## First pass

Open your copy of `quills/` in your agent. Give it only [posts.csv](posts.csv) by attaching the file or pasting the rows. Keep the second file and answer key aside.

> Group these messages into cases. How many lift failures does the sample report? How many are still awaiting confirmation of a repair? Count worries separately. Show which messages support each answer and keep the case IDs for the next step.

If the agent needs directions, point it to [code-social-cases](../../quills/personal/skills/code-social-cases/SKILL.md). Before proceeding, check which rows the agent grouped and why.

## New evidence

Now give the same agent [update.csv](update.csv). In a fresh session, supply the original rows, the case tables and the previous answers too.

> Add this row to the cases. Recheck each finding using the same definitions. Show me what changed, what stayed the same and why.

The second task uses [refresh-social-findings](../../quills/personal/skills/refresh-social-findings/SKILL.md) after updating the cases. Try supplying the update again. Compare the result with the [answer key](expected.md).

## Use your own data

If you already have an export, skip both collectors. Work on a copy you have permission to analyse. Remove identifying details and use consistent aliases if authorship matters. Make sure your agent may process the material.

| Columns in the sample | What to supply |
|---|---|
| `source`, `id`, `text` | A source label, a stable row reference and the message itself. |
| `date`, `author` | An ISO date or timestamp and an optional alias. |
| `thread`, `parent`, `context` | Conversation ID, parent row ID and background needed to read the message. |
| `url` | An optional link if you can safely retain it. |

Leave unknown values blank. Tell the agent what counts as one case, how to recognise a follow-up and what evidence would change your mind. Start with a small sample you can check yourself.
