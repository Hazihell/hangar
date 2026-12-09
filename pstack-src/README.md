# pstack source: upstream plus our layer

`pstack/` at the repository root is the stack agents use. It is generated: never edit it. It is built from two things kept here.

| Path | What it is |
| --- | --- |
| `UPSTREAM` | The upstream repository, the pinned commit, and the paths vendored from it, one `paths.<upstream>=` line per upstream (pstack, and the cursor-team-kit pieces pstack calls) |
| `upstream/` | Those paths at that commit, unedited: [cursor/plugins](https://github.com/cursor/plugins)' `pstack/` folder, its harness-tree generator `scripts/generate-pstack-harness-trees.mjs`, and the four cursor-team-kit skills that pstack calls (`deslop`, `verify-this`, `control-ui`, `control-cli`) |
| `layer/NNNN-*.patch` | Our changes, applied in name order. Each is one change, made with `git format-patch`, and opens with its reason and its evidence |

The build applies the layer to `upstream/`, then runs upstream's own generator, which the layer points at this stack. The generator does what it does for upstream's Claude Code tree (it copies the skills and agents, leaves out the guide, the README and the Cursor-only skills, rewrites links to files the tree leaves out, checks skill names and dangling links, and writes the manifests), with one difference: there is no adapter for a session to read. Two build inputs, both in the layer and neither copied into the tree, rewrite the skills themselves:

- `pstack/docs/harness/montroop.mjs`: ordered rules from each Cursor name or sentence to what a Montroop Claude Code session runs, and the list of Cursor names that must not survive.
- `pstack/rules/pstack-models.md`: the model and effort for each role, written into every skill that names the role.

The build fails when a rule matches nothing (upstream changed the text under it) or when a rendered skill or agent still says a Cursor name, and prints each as a `FAIL` line with the rule or the `file:line`. A skill that names another skill gets one line on running it by path, because pstack skills are hidden from the Skill tool.

The tree installs where the old copy was. `~/.agents/pstack` holds it, each of its skills is linked into `skills/` (`skills/<name> -> ../pstack/skills/<name>`, kept in step by the build), and `claude/agents/` links its agents.

## Commands

```bash
bin/pstack-sync [<ref>]          # pull upstream at <ref> (default main), re-apply the layer, rebuild pstack/
bin/pstack-sync --dry-run <ref>  # the same, writing nothing
bin/pstack-sync --build          # rebuild pstack/ after changing the layer or upstream/
bin/pstack-sync --check          # fail when pstack/ is not what --build makes
bin/pstack-sync --build --out <dir> --without 0007   # a tree without some changes, for a lab ablation
```

A pull prints each change as `clean`, `merged` (applied by a three-way merge) or `CONFLICT` with each conflicting file, the upstream it belongs to and its line ranges, then the commits and files that changed in each upstream, then what the rebuild changed. A change counts as conflicting only where it clashes with upstream itself: the report applies each conflicting change's side of the clash before judging the next, and lists separately the changes that only wait on an earlier conflict. On a conflict it writes nothing and keeps its work repository, with the new upstream and every change that applies as it stands, and prints which changes to finish there, in order. When the generator fails after a clean apply, a map rule no longer matches or upstream added a Cursor name: fix the rule in the map's change with `--edit`, as for a conflict.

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
- `Evidence:` one of:
  - the lab measurement behind it (wave, scenarios, step ids, before and after at n of at least 3 on Opus 5.5 at effort high);
  - for a change needed only for correctness (a path, a name, a missing dependency), the failure it fixes;
  - for a scope change (what this stack does or leaves out, such as no CI watching), that it is one and why;
  - for a change still being measured, the baseline failure it targets and `Pending:` with what will be measured.

A change with no evidence does not go in. A change whose evidence stops holding, after a pull or after its pending measurement, comes out. Changes may build on each other, so `--without` leaves out only a change that later changes do not touch.
