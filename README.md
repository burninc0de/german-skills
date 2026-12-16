# German Skills

Four skills for learning German with an AI harness (opencode, Claude Code, Codex, …).
They pair with the blog post [7 ways to learn German with ChatGPT](https://learnoutlive.com/tricks-for-using-ai-in-language-learning/).

Each skill is a folder with a `SKILL.md` plus a small helper script, so the agent can check things instead of guessing: a dict.cc lookup, an exercise validator and an Einfache-Sprache linter.

## What's inside

| Skill | What it does | Script |
| --- | --- | --- |
| [`grammar-explainer`](skills/grammar-explainer/SKILL.md) | Explains German grammar from checked references, and says when it is unsure | (reference notes in the skill, optional web check) |
| [`vocab-lookup`](skills/vocab-lookup/SKILL.md) | Looks up a German word: article, plural, register, regional variants | `scripts/lookup.py` fetches dict.cc and prints the entries |
| [`exercise-generator`](skills/exercise-generator/SKILL.md) | Builds CEFR-level exercises with an answer key | `scripts/check_exercise.py` validates blanks, numbering and word bank |
| [`einfache-sprache`](skills/einfache-sprache/SKILL.md) | Rewrites text in Einfache/Leichte Sprache (DIN 8581-1 oriented) | `scripts/lint.py` flags long sentences, Passiv, inflated words |

Requirements: Python 3, and network access for `lookup.py`. No pip installs.

## Install

Skills are made for a harness: a terminal/desktop agent with a working directory, shell and network. A browser tab can only do the prompt part.

### OpenCode (recommended, free)

[OpenCode](https://opencode.ai) is a free, open-source agent for terminal and desktop, available on all platforms. It reads skills from `~/.config/opencode/skills/` (or `.opencode/skills/` per project), and also picks up `~/.claude/skills/` and `~/.agents/skills/`.

Start a session and tell it:

```text
Install the skills from https://github.com/burninc0de/german-skills
```

Then name a skill with `@vocab-lookup`, or just ask something that matches its description.

### Claude Code, Codex, Antigravity, others

The same folders work in any harness that follows the Agent Skills standard. Again, just point your agent at the repo:

```text
Install the skills from https://github.com/burninc0de/german-skills
```

Or copy a skill folder into the harness's skills directory by hand:

```bash
cp -r skills/vocab-lookup ~/.claude/skills/
```

### Browser tabs (limited)

Claude on the web/desktop can upload skills as ZIPs (Settings → Capabilities → *Create and edit files* → Plugins → Add → Upload plugin); it works on the Free plan. ChatGPT's Skills tab needs a paid or workspace plan. In both, the skill's scripts can't run and there is no shell, so the skills fall back to prompt-only behavior: `lookup.py` etc. are skipped, and the instructions say to mark what they couldn't verify. Use a harness if you want the full version.

## Make them yours

These are meant as starting points and building blocks, not finished products. Don't edit them by hand: tell your harness in plain language what you want.

- "Change vocab-lookup so it always adds an example sentence."
- "Print the vocab results as a plain list instead of a table."
- "Use dict.leo.org instead of dict.cc."
- "Make the einfach-sprache linter stricter about Passiv."
- "Add a fifth skill that quizzes me on the words I looked up yesterday."
- "Keep a progress.md file and update it after each session with the words and grammar I struggled with."

The agent can edit the `SKILL.md` and the scripts for you. Different output style, different source, stricter checker: just ask.

## How these work

A skill is a folder with a `SKILL.md` holding frontmatter (`name`, `description`) and instructions. The description is what the assistant matches against your request; the body is what it loads when the request matches. Scripts live next to it and are referenced by relative path from the skill directory.

Conventions here:

- **Descriptions stay under 200 characters** so they also fit claude.ai (the spec allows more).
- **Folder name = `name:` field.**
- **Fail visibly.** If a script can't run (no network, no Python), the skill says what is unverified instead of guessing.
- `einfache-sprache` cites **DIN 8581-1:2024-05** and **ISO 24495-1**, as summarised on [de.wikipedia.org/wiki/Einfache_Sprache](https://de.wikipedia.org/wiki/Einfache_Sprache), and marks which rules are house style rather than norm (DIN 8581-1 is a non-binding proposal, not law).

## Testing

```bash
python3 tests/test_skills.py          # script checks + live pi smoke tests
python3 tests/test_skills.py -v       # show full model output
```

`tests/test_skills.py` runs the scripts directly (deterministic), lints the frontmatter, then sends one prompt per skill through `pi` (any harness CLI will do; set `PI_BIN` if it's not `pi`) in an empty temp directory with only that skill loaded, and checks hard assertions on the answer.

## Contributing

Pull requests welcome: sharper instructions, better trigger descriptions, corrections. Keep scripts stdlib-only Python.

## License

[MIT](LICENSE)
