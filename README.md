# quills starter

A folder for the things you’d like to stop explaining to your AI agent.

Open it in Codex or Claude Code. Tell your agent how you like to work, give it a job and change the instructions together as you go. Everything you keep is yours to read, edit and take to another agent.

**[Open the template](quills/) · [Browse the examples](#examples) · [Choose a skill](#skills)**

## Start with a job you have today

1. Choose **Code → Download ZIP** on GitHub and unzip the download. Copy just the `quills` folder somewhere private. If you already have your own system, keep the two folders separate.
2. Open your copy of `quills` in Codex or Claude Code. You can also read the files in any text editor. A file ending in `.md` is plain text with a little formatting.
3. Try this in a fresh chat.

> Help me make this folder my own. Ask me what I’m working on today. Ask one question at a time. As we work, point out one thing worth remembering for next time. Show me where you’d put it before changing anything.

You can leave most of the templates blank. If you only ever change [how you like to write](quills/WRITING.md), you’ll already have something useful.

### Come back tomorrow

Open a new chat in the same folder, perhaps in the other agent. Ask it to pick up where you left off. Ask which files it read. If it missed something, look at those files together before adding more instructions.

On another computer you’ll need the latest copy of the folder. Each agent needs its own access to any connected tools.

## Inside the folder

| Start here | What it does |
|---|---|
| [AGENTS.md](quills/AGENTS.md) and [CLAUDE.md](quills/CLAUDE.md) | Codex starts with the first file. Claude Code follows a one-line import to the same instructions. |
| [Writing](quills/WRITING.md) and [behaviour](quills/BEHAVIOUR.md) | Set your preferences and decide what needs your permission. |
| [The folder map](quills/README.md) | See what the agent reads every time, what it looks up for a particular job and who updates each file. |
| [Work](quills/work/) and [personal](quills/personal/) | Keep current decisions in plans. Keep material worth returning to in knowledge. |
| [Lessons](quills/LESSONS.md) | Trace a recurring mistake to the change you made and the next job you checked it on. |

## Examples

Each example is a small exercise you can try independently. They sit outside the template. Keep only the ideas you like.

| If you want to… | Try this |
|---|---|
| Teach an agent your taste | [Compare two edits and explain your choice](examples/writing/) |
| Decide how much to delegate | [Draw the line between drafting and sending](examples/behaviour/) |
| Pick up a project in a new chat | [Separate a decision from a preference](examples/memory/) |
| See whether a correction helped | [Try it on another piece of work](examples/feedback-loops/) |
| Reuse a design choice | [Describe what you like about a layout](examples/styles/) |
| Analyse a set of posts | [Check what changed when one more message arrived](examples/social-listening/) |

## Skills

A skill is a set of instructions for a recurring job. Ask for the job in your own words. The [map](quills/README.md) tells the agent what to open. If it misses, point it to the relevant `SKILL.md` below.

| Skill | What to give it |
|---|---|
| [Edit content](quills/personal/skills/edit-content/SKILL.md) | A draft, an audience and how much you want changed. |
| [Plan work](quills/personal/skills/plan-work/SKILL.md) | Last week’s outcomes, open commitments and this week’s constraints. |
| [Make a Google Doc](quills/personal/skills/make-google-doc/SKILL.md) | An agreed draft and a style. Creating a Doc needs an authorised connection. |
| [Collect X posts](quills/personal/skills/collect-x-posts/SKILL.md) | A search and a limit for a recent sample. |
| [Collect Reddit threads](quills/personal/skills/collect-reddit-threads/SKILL.md) | A search and limits for threads and replies. |
| [Group posts into cases](quills/personal/skills/code-social-cases/SKILL.md) | Posts from either source or your own export, plus what you want to count. |
| [Revisit findings](quills/personal/skills/refresh-social-findings/SKILL.md) | Coded cases and a conclusion you want to check again. |

**Already have data?** Skip both collectors. [Try the sample](examples/social-listening/) with no social account, API key or paid search. Live collection is optional and needs Python 3.10 or later, your own approved access and a check of current provider costs. Your agent’s usual service charges may apply.

## Make it yours

Keep personal material, credentials and private work out of shared copies. For a second opinion, give another agent only the material it needs and permission to read it.

Every so often, read the 4 opening files aloud. Listen for instructions you’ve written twice or only need for one job. Ask your agent to show what it would move or cut before making any changes.
