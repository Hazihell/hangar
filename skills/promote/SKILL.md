---
name: promote
description: Promote ola-ui `bugfix` to `staging` up to the newest commit QA has verified, after the user picks the point from a Sherlock-rated table; also the urgent-fix merge-back and the `master` mirror.
---

# Promote

`staging` is what prod runs, and it moves only by merging `bugfix` up to one commit (`docs/branching.md` in ola-ui has the flow). This skill picks that commit from Sherlock and hands it to the repo's `pnpm promote`. The user is the only one who moves `staging`: every push here waits for their yes to the exact point.

Repo: `~/Dev/99x/ola-ui`. Gitea timeouts: `vpn up` (`~/.local/bin/vpn`) and retry.

## Steps

1. **Rate the range.** `git fetch origin`, then `python3 -I <this folder>/check.py`. It lists every first-parent `bugfix` commit not on `staging`, oldest first:
   - ✅ bug Resolved Verified / Closed / Resolved Deployed, or task Ready to Release / Done
   - ⚠️ bug Resolved Fixed (waiting on QA), task still in progress or With QA, or no Sherlock id
   - ❌ bug New / Reopened / Assigned / Clarifications, or task Cancelled / On Hold
   - `·` rides along: version bumps and merges, commits that touch no app code (docs, specs, skills, scripts, CI), and a commit reverted inside the range together with its revert
   - a commit naming several records (`Sherlock: <id>, <id>` trailer in the body) takes its worst mark

   The **safe point** is the newest commit with only ✅ and `·` at and below it. Done when you hold the table and the safe point (or know there is none).

2. **Ask the user.** Show the table (short: mark, sha, record, status) and offer: promote to the safe point, or to a later commit they name with the ⚠️/❌ in between listed as what they accept. Exceptions always exist (no ticket, a task promoted with bugs still open, an urgent ask, a fix QA can't reach): for each ⚠️/❌ they let through, record it with `check.py --accept <id-or-sha> --why "<their reason>"`. It then shows ✅ with that reason on every later run; `--exceptions` lists them all for the report. A ❌ sitting at the bottom for more than a day is the moment to propose reverting its PR on `bugfix`. Done when the user names one sha (or says wait).

3. **Promote.** From the repo, `pnpm promote <sha> --yes` (the user's choice in step 2 is the yes its push prompt would ask for). Run it as a background job when it outlasts the call. It stops on any conflict outside the `package.json` version line, on a failed install or typecheck, or when `origin/staging` moved: report what it printed and leave the rest to the user. Done when `origin/staging` holds the merge and the bump.

4. **Report.** New staging version and sha, the range merged (first and last PR), every ⚠️/❌ that went up with the user's acceptance.

## Other branches

- **Urgent fix landed straight on `staging`** (`pnpm promote` warns about staging commits missing from `bugfix`): `pnpm promote --back --yes` merges `staging` back into `bugfix`. Ask the user first, same as step 2.
- **Prod took a staging tag**: when the user says so, `pnpm promote --mirror --yes` fast-forwards `master` to `staging`.
- **`pnpm promote` missing** (the scripts PR not merged yet): stop after step 2 and say so; the manual fallback is a worktree from `origin/staging`, `git merge --no-ff <sha>`, edit only the `"version"` line back to staging's value, `pnpm bump-version --no-diff`, `pnpm install --frozen-lockfile`, `pnpm typecheck`, push `HEAD:staging`, with the user's yes.
