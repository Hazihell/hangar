---
name: linear
description: "Linear tickets for Roger through the Linear tools: create, update, assign, comment, attach screenshots or videos, turn a drafts file into tickets, or work on a ticket, moving its status as the work goes."
---

# Linear

Every write is real and carries Roger's name. The Linear MCP tools can drop out mid-session; when a call says a tool is missing, load it again with ToolSearch (`select:mcp__claude_ai_Linear__<name>`) before calling it absent.

## Private to Roger

Linear is Roger's own tracker, so it stays between Roger and his agents. The work that ships names only the change: branch names, commit messages, PR titles and bodies, code, comments and tests carry no ticket identifier (`HAZ-12`), no `linear.app` link, and no mention of Linear. A branch is named for its change (`fix/restricted-access-message`), never from Linear's suggested `gitBranchName`. A worker briefed on a ticket is told the same, in its brief.

## Defaults

| Repo | Team | Project |
|---|---|---|
| `ola-ui`, `ola-ui-*` | Hazihell (`HAZ`) | OLA (`P-HAZ-4`) |
| `olalib`, `olalib-*` | Hazihell (`HAZ`) | Olalib (`P-HAZ-3`) |

Another repo, or a request that names no project: ask. "OLA UI" means the OLA project.

A new ticket is assigned to Roger (`assignee: "me"`) and sits in Backlog. Labels only as Roger names them, with one standing rule: a ticket asked for by someone at SteepRock other than Roger (an `@steeprockinc.com` reporter, such as Alan or Alyssa) gets the `SteepRock` label, so stakeholder requests stand apart from Roger's own work. Create the label in the team if `list_issue_labels` does not find it.

## Priority

Set one on every new ticket, from what the ticket says, unless Roger names it:

- **Urgent (1):** broken in production for users with no workaround, or the reporter said urgent or asap.
- **High (2):** wrong data or a broken flow users hit in their daily work, or a stakeholder singled this item out as a priority.
- **Medium (3):** visible but workable: layout, spacing, a control that needs an extra click, a requested improvement.
- **Low (4):** cleanup, refactors, failing tests, polish no user asked for.

Give the reason in a few words when reporting the ticket, so Roger can overrule it.

## Before a write

- **Duplicates:** before creating, `list_issues` in the project with a `query` of the ticket's key words. A match gets updated, not created twice.
- **Interrupted call:** a create or update that ends without a result may still have landed. `list_issues` (or `get_issue`) first, and retry only what is missing.

## Writing a ticket

The reader is whoever picks it up, human or agent. In order:

- **Title:** Title Case, and says what to do: "Hide the Seniority Line in Employment History", not "Employment history issue".
- **What happens:** the screen, the tab, what the user sees. Short sentences, one term per concept.
- **The reporter's words**, quoted, when the ticket comes from feedback.
- **Expected:** the behaviour when it is done, checkable.
- **Example:** a URL that shows it, when there is one.
- **Screenshots and videos** the source carried (see Attachments).
- **Source:** a link back to where it was asked (Slack permalink, thread, doc).
- **Agent notes**, last, collapsed: file paths, the code that causes it, what to check first, related PRs. Opens with `+++ Agent notes` and closes with `+++` on its own line.

A drafts file Roger wrote goes in as written: its title and body, unchanged.

## Attachments

Every screenshot and video the source carried goes into the ticket. One file at a time, because each signed URL expires in 60 seconds:

1. Get the file local, under a descriptive name (`where-care-happens-scroll.png`, not `image.png`) in the scratchpad. A Slack file comes from `slack_read_file`, which saves images and videos to a local path it prints.
2. `prepare_file_upload` with the filename, the exact byte size (`stat -c %s`) and the type from `file --mime-type -b`.
3. At once: `scripts/upload.sh <file> '<uploadRequest.url>'`. It prints `200` when the file is in.
4. Put the returned `markdown` in the description: images render inline (`![…](…)`), a video lands as a link.

An `assetUrl` can be reused in several tickets without uploading again. To see which screen a video shows, pull a frame: `ffmpeg -loglevel error -ss 3 -i <video> -frames:v 1 frame.png`.

## Status

A ticket's status follows the work on it, moved at the moment the work changes stage:

| When | Status |
|---|---|
| Work on it starts: code, a diagnosis, a worker briefed | In Progress |
| Its PR is opened | In Review |
| The PR merges, or Roger says it shipped | Done |
| Work on it stops before a PR | Todo |
| Roger drops it | Canceled |

When the work is delegated, whoever briefs the workers moves the ticket, and the workers leave it as it is. For a team other than Hazihell, `list_issue_statuses` gives its names.

## Updating

`patch` anchors must match the stored text, and Linear rewrites some markdown on save: `+++` becomes `>>>`, `- ` bullets become `* `. When an anchor misses, `get_issue` and copy the stored text.

## Reporting back

List each ticket touched with its identifier as a link (`[HAZ-12](https://linear.app/hazihell/issue/HAZ-12)`) and what was done to it.
