# pstack source: upstream plus our layer

`pstack/` at the repository root is the stack agents use. It is generated: never edit it. It is built from two things kept here.

| Path | What it is |
| --- | --- |
| `UPSTREAM` | The upstream repository, the pinned commit, and the paths vendored from it |
| `upstream/` | Those paths at that commit, unedited: [cursor/plugins](https://github.com/cursor/plugins)' `pstack/` folder, its harness-tree generator `scripts/generate-pstack-harness-trees.mjs`, and `cursor-team-kit/skills/deslop` |
| `layer/NNNN-*.patch` | Our changes, applied in name order. Each is one change, made with `git format-patch`, and opens with its reason and its evidence |

The build applies the layer to `upstream/`, then runs upstream's own generator, which the first change points at this stack. The generator does what it does for upstream's Claude Code tree: it copies the skills, agents, guide and adapter, puts one adapter line into every `SKILL.md` that uses Cursor names, rewrites links to files the tree leaves out, and fails when the adapter has no row for a Cursor name a skill uses. Here the adapter is `docs/harness/montroop.md`, which maps those names to Claude Code and Montroop sessions, and the tree adds `rules/pstack-models.md`, the models rule.

The tree installs where the old copy was. `~/.agents/pstack` holds it, each of its skills is linked into `skills/` (`skills/<name> -> ../pstack/skills/<name>`, kept in step by the build), and `claude/agents/` links its agents.

## Commands

```bash
bin/pstack-sync [<ref>]          # pull upstream at <ref> (default main), re-apply the layer, rebuild pstack/
bin/pstack-sync --dry-run <ref>  # the same, writing nothing
bin/pstack-sync --build          # rebuild pstack/ after changing the layer or upstream/
bin/pstack-sync --check          # fail when pstack/ is not what --build makes
bin/pstack-sync --build --out <dir> --without 0007   # a tree without some changes, for a lab ablation
```

A pull prints each change as `clean`, `merged` (applied by a three-way merge) or `CONFLICT` with the file and line ranges, then the upstream commits and files that changed, then what the rebuild changed. On a conflict it writes nothing and keeps its work repository, with the new upstream and the clean changes applied, and prints how to finish there. The generator also fails when upstream starts using a Cursor name the adapter does not map; add the row to the adapter's change.

Set `PSTACK_UPSTREAM` to a local clone of cursor/plugins to pull from it without a download.

## Changing the layer

```bash
bin/pstack-sync --edit /tmp/pstack-edit     # a git repo: tag `upstream`, then one commit per change
cd /tmp/pstack-edit                         # edit, commit, `git commit --fixup`, `git rebase -i --autosquash upstream`
bin/pstack-sync --export /tmp/pstack-edit   # writes layer/ back and rebuilds pstack/
```

Each commit is one change, and its message is the change's header:

- the subject, as `type(pstack): what the change does`;
- the reason in plain terms: what upstream does, why it does not work or is not good enough here, what the change does instead;
- `Evidence:` the lab measurement behind it (wave, scenarios, step ids, before and after at n of at least 3 on Opus 5.5 at effort high), or, for a change needed only for correctness (a path, a name, a missing dependency), the failure it fixes.

A change with no evidence does not go in. A change whose evidence stops holding after a pull comes out.
