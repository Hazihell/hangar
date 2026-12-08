# pstack in Claude Code and Montroop

pstack skills use Cursor names. This stack runs them in Claude Code sessions: a Montroop mon or submon (a Claude Code session that Montroop starts), or a plain `claude` session on the same machine. Read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` is `~/.agents/pstack`, the folder that holds `skills/`, `agents/`, `docs/` and `rules/`. If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

## Tools

| Cursor | Here |
| --- | --- |
| `Task` | `Agent`. |
| A Project worker | A Montroop submon, started with Montroop's `subagent` tool when the session has it. Without that tool, an `Agent` subagent with `isolation: "worktree"`. |
| `AskQuestion` | `AskUserQuestion` when the session has it. Montroop sessions and `-p` mode do not, so ask in plain text in your reply. |
| Open a todolist, or copy steps into the todolist tool | Use `TodoWrite` if the session offers it. Otherwise keep the list in your reply and update it at each phase. |
| Run another pstack skill (`/name` or "the **name** skill") | `Read` `<pstack>/skills/<name>/SKILL.md` and follow it. pstack skills set `disable-model-invocation`, so the `Skill` tool refuses them. When you tell the user to type it, write `/<name>`. |
| `Grep`, `Glob` | `Bash` with `rg` when the session has no `Grep` or `Glob`. |

## Subagent fields

| Cursor | Here |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"` |
| `poteto-agent`, `comment-sicko` | `subagent_type: "poteto-agent"`, `subagent_type: "comment-sicko"`. They are user agents from `<pstack>/agents/`, so their names have no `pstack:` prefix. If the session's agent list lacks one, spawn `general-purpose` and open its brief with "Read `<pstack>/agents/<name>.md` and act as that agent." |
| The `model:` line in `poteto-agent`'s file | The installed file runs it on `opus` at `high`. Pass `model` and `effort` on every `Agent` call that spawns `poteto-agent` anyway, from the role's line, so each role gets its own model. |
| `readonly: true` | `subagent_type: "Explore"`. It keeps `Bash`, so the brief also says "do not edit files", and you check `git status` afterward. |
| `readonly: false` | `general-purpose`. It keeps the session's MCP servers. |
| `environment: "cloud"` | `isolation: "worktree"`. Name the branch or commit the worker checks out. |
| `environment: "local"` | Omit. |
| `cloud_base_branch: <b>` | Tell the worker to check out `<b>` first. |
| `run_in_background: true` | Omit. Subagents run in the background by default and notify you when they finish. |
| `resume` | Spawn a new agent and paste the earlier result into its brief. |
| `file_attachments` | List the paths in the brief. |

## Models

| Cursor | Here |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`, such as `claude-opus-5-5-xhigh-fast` | `model: "opus"` and `effort: "high"`. `model` takes only `opus`, `sonnet`, `haiku`, `fable`. Drop `-fast`. An effort above `high` (`xhigh`, `max`) is `high`: this stack never runs above it. |
| A `gemini-*`, `grok-*`, `gpt-*` or other non-Claude slug | This stack runs Claude models only. Omit `model` so the agent runs on the session model, and say so. |
| `auto` or `inherit-parent` | Omit `model`. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `<pstack>/rules/pstack-models.md`. When `~/.claude/rules/pstack-models.md` links to it, Claude Code loads it into every session, so its role lines are already in context. If they are not, read the file. If the role's line is missing, use the skill's default slug, mapped with the rows above. |
| A role value `<model> <effort>`, such as `opus high` | `model: "opus"` and `effort: "high"`. |

## setup-pstack

This stack ships its models rule, `<pstack>/rules/pstack-models.md`, so do not write another. When the user runs `/setup-pstack`, show them that file and its roles, and skip steps 1 to 6. A change to a role is a change to this stack's source, as Paths says for any pstack file.

## Paths

| Cursor | Here |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.claude/skills/`, `~/.agents/skills/` (`~/.claude/skills` links there). |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `<pstack>`. This stack is not a plugin. `<pstack>` is generated, so never edit it. A change to a pstack file is a change to the stack's source, `pstack-src/` in the repository that holds `<pstack>` (`~/.agents`); its README says how. |
| `.cursor/rules/*.mdc`, always-applied rules | `CLAUDE.md`, or `AGENTS.md` when no `CLAUDE.md` exists. Claude Code never reads `.mdc` files. The model rule is the exception. See Models. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists. The tree ships the skills, `docs/guide/`, and `README.md`. Read the local copy and never fetch it. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `<config>/projects/<slug>/<session>.jsonl`, where `<config>` is `$CLAUDE_CONFIG_DIR` when set (Montroop sets it per account) and `~/.claude` otherwise. The slug is the workspace path with each character other than a letter or digit changed to `-`, so `/Users/you/my.proj` is `-Users-you-my-proj`. The newest `.jsonl` directly in that folder is the current session. Its `<session>/subagents/` folder holds subagent transcripts. Read only this workspace's folder. |
| `.cursor/worktrees/<repo>/<name>` | Wherever `git worktree list` says. Claude Code puts its own under `.claude/worktrees/`, and Montroop puts a submon's in its scratch folder. |

## Cursor-only features

Claude Code and Montroop have no Cursor Automations, Bugbot, Cursor cloud agents, or built-in PR tool. When a step needs one, put one line in your reply, `Skipped here: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, such as a URL or a key, leave a placeholder and name it in the line.

| Cursor | Here |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads, so triage them with the forge command that the step gives. Skip a step that starts, waits for, or configures Bugbot when the PR has no Bugbot check or comment. |
| Cursor cloud agents, "the VM" | `environment: "cloud"` maps to a worktree, as in Subagent fields, and the VM is your session. Skip a step that needs the cloud agent itself, such as its dashboard status or its own machine. |
| A built-in PR tool | Use the forge command that the step gives, such as `gh pr create`, or `tea` for a Gitea remote. That is not a skip, so write no line. |
| Cursor's `/loop` | The `loop` skill when the session lists it. Otherwise wait on the event with a background `Bash` command (`run_in_background: true`) that exits when the event happens or a check fails; its exit wakes you. A mon with Montroop's `schedule` tool uses it for timed wakes. |
| `control-ui`, `control-cli` from `cursor-team-kit` | For a UI, the `browser` or `capture` skill when the session lists one, or the session's own headless browser. For a CLI, a scripted run of the real command whose output you read. |
| `/deslop` from `cursor-team-kit` | The **deslop** skill, which this stack ships at `<pstack>/skills/deslop/SKILL.md`. The `Skill` tool runs it, or read it and follow it. That is not a skip, so write no line. |
| Cursor's built-in `create-skill` | The `writing-for-agents` skill when the session lists it. Otherwise write `SKILL.md` with `name` and `description` frontmatter, as Claude Code's skills use. |
| `/visualize` | A Mermaid diagram for how things connect, or a chart image a script draws for numbers. |
| Cursor's built-in babysit skill, Custom Modes, plan mode | None here. Follow the pstack skill or playbook as written. |
