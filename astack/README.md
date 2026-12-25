# aStack

A rigorous way for a coding agent to work, in any harness: understand the problem, make the smallest change, prove it works.

It is a mode, not a workflow. You turn it on, talk normally, and it uses as much rigor as the job needs. It is one plain skill folder with no hooks, scripts or model names.

Based on [pstack](https://github.com/cursor/plugins) by Lauren Tan, rewritten to be much smaller and to not depend on any one tool.

## Install

```sh
git clone https://github.com/K1erans/vSkills ~/vSkills
```

Then link `astack/skills/astack` into the folder your harness reads:

| Harness | Folder | Turn it on |
|---|---|---|
| Codex | `~/.agents/skills` | `$astack` |
| Pi | `~/.agents/skills` | `/skill:astack` |
| Antigravity | `~/.agents/skills` | `/astack` |
| Cursor | `~/.agents/skills` | `/astack` |
| Gemini CLI | `~/.agents/skills` | "use astack" |
| Claude Code | `~/.claude/skills` | `/astack` |

```sh
mkdir -p ~/.agents/skills ~/.claude/skills
ln -s ~/vSkills/astack/skills/astack ~/.agents/skills/astack
ln -s ~/vSkills/astack/skills/astack ~/.claude/skills/astack
```

To update, run `git pull`.

Antigravity can also install it as a plugin, instead of the link: `agy plugin install https://github.com/K1erans/vSkills/tree/main/astack`.

For anything else, tell the agent: `Read ~/vSkills/astack/skills/astack/SKILL.md and work that way.` Put that line in `AGENTS.md` to have it always on.

## What's inside

- [`SKILL.md`](skills/astack/SKILL.md): the rules, the principles, and when to use other agents.
- [`playbooks/`](skills/astack/playbooks): nine short guides, read only when one fits. Feature, bug fix, refactor, performance, investigate, design, review, long run, ship.

It won't push, open a PR, merge or deploy unless you've said to.

## License

MIT. See [LICENSE](LICENSE).
