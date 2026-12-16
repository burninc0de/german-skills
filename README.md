# German Skills

Four small, instruction-only skills for learning German with an AI assistant.
They pair with the blog post [Building Your Own Language Tutor](https://learnoutlive.com/…).

No scripts, no network required. Each skill is one `SKILL.md` — readable in under a minute, forkable, improvable.

## What's inside

| Skill | Use it when you want to… | Fixes the classic failure of… |
| --- | --- | --- |
| [`grammar-explainer`](skills/grammar-explainer/SKILL.md) | Understand why a German sentence is right or wrong — case, word order, tense | confident dative/accusative swaps |
| [`vocab-lookup`](skills/vocab-lookup/SKILL.md) | Look up a word or phrase: article, plural, register, regional variants | thin "Wald = forest" glossaries |
| [`exercise-generator`](skills/exercise-generator/SKILL.md) | Get level-appropriate practice with an answer key | answer keys that reject valid answers |
| [`einfach-sprache`](skills/einfach-sprache/SKILL.md) | Rewrite a text in Einfache or Leichte Sprache | — (codifies the 7 rules, follows DIN 8581-1) |

## Install

### Claude (web or desktop)

Claude skills work on the Free plan too.

1. Turn on **Create and edit files** under **Settings → Capabilities** (called *Code execution and file creation* in some layouts).
2. Make a ZIP of one skill folder — the folder itself must be at the top level of the archive:

   ```bash
   cd skills
   zip -r vocab-lookup.zip vocab-lookup
   ```

3. Go to **Plugins → Add → Upload plugin** and upload the ZIP.
4. Make sure the skill is toggled on.

### ChatGPT (web)

> **Note:** as of this writing, ChatGPT skills are not available to free accounts. You need a paid or workspace plan.

1. In the sidebar, open **Plugins** and switch to the **Skills** tab.
2. Select **Add → Upload from your computer** and pick the `SKILL.md` (or paste it via *Create with editor*).

### Claude Code and other harnesses

The same files work unchanged wherever skills are supported. With the [`skills`](https://github.com/vercel-labs/skills) CLI:

```bash
npx skills add burninc0de/german-skills                  # pick interactively
npx skills add burninc0de/german-skills --skill vocab-lookup -g -a claude-code
```

Or just copy a folder into your agent's skills directory:

```bash
cp -r skills/grammar-explainer ~/.claude/skills/
```

### OpenCode (free harness)

[OpenCode](https://opencode.ai) is a free, open-source agent for the terminal and desktop, available on all platforms, with native skill support. It reads the same `SKILL.md` folders from `~/.config/opencode/skills/` (global) or `.opencode/skills/` (project) — and it also picks up `~/.claude/skills/` and `~/.agents/skills/`, so anything installed for Claude Code works out of the box.

```bash
npx skills add burninc0de/german-skills --skill '*' -a opencode -g
# or, by hand:
mkdir -p ~/.config/opencode/skills
cp -r skills/* ~/.config/opencode/skills/
```

Start a new session and mention a skill as `@vocab-lookup`, or just ask a question matching its description.

Harnesses can also run tools, which is where `vocab-lookup` gets really fast: dict.cc has no official API, but its full dictionary can be downloaded, imported into SQLite, and wrapped in a CLI. Point the skill at it and lookups work offline in ~50 ms.

## How these work

A skill is a folder with a `SKILL.md` holding frontmatter (`name`, `description`) and instructions. The description is what the assistant matches against your request; the body is what it loads when a request matches. The full rules are in each file — nothing is hidden.

A few conventions here:

- **Instruction-only.** No scripts execute, nothing fetches without web access. When a skill checks a source, it says so; when it can't, it says what is uncertain instead of guessing.
- **Descriptions stay under 200 characters** so they upload cleanly to claude.ai (the spec allows more).
- **Folder name = `name:` field.**
- `einfach-sprache` cites **DIN 8581-1:2024-05** and the international **ISO 24495-1**, as summarised on [de.wikipedia.org/wiki/Einfache_Sprache](https://de.wikipedia.org/wiki/Einfache_Sprache), and marks which rules are house style rather than norm (DIN 8581-1 is a non-binding proposal, not law).

## Contributing

Pull requests welcome: sharper instructions, better trigger descriptions, corrections. Keep skills short and instruction-only — if a change needs code, explain why in the PR.

## License

[MIT](LICENSE)
