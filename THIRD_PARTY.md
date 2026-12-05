# Third-party skills

These skills are copied from their upstream projects, under those projects' licenses. The license texts are in `licenses/`. Local edits may differ from upstream; `git log` shows them.

| Source | License | Skills |
| --- | --- | --- |
| [cursor/plugins](https://github.com/cursor/plugins), folder `pstack/` | MIT ([text](pstack/LICENSE)) | everything in `pstack/`, vendored with `git subtree` (`bin/pstack-sync` pulls newer versions) |
| [cursor/plugins](https://github.com/cursor/plugins), folder `cursor-team-kit/` | MIT ([text](licenses/cursor-team-kit.txt)) | `deslop` |
| [humanlayer/skills](https://github.com/humanlayer/skills) | MIT ([text](licenses/humanlayer-skills.txt)) | `show-me` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | MIT ([text](licenses/mattpocock-skills.txt)) | `domain-modeling`, `grilling`, `writing-for-agents` |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 ([text](licenses/pbakaus-impeccable.txt)) | `impeccable`, and the `impeccable-*` sub-agents in `claude/agents/` |

Everything else (`AGENTS.md`, `bin/`, `tests/`, `claude/` apart from the sub-agents above, and the remaining skills) is my own.
