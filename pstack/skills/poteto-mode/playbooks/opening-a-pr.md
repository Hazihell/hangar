### Opening a PR

Invoked at the end of every other playbook, where the repository uses PRs. Where it does not, the hand-off is a local merge, per the Shipping playbook's hand-off step.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run poteto-mode's review before hand-off before you open the PR, once per head: Shipping's verifier is that review. Run the **deslop** skill over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Stack follow-ups by base branch. Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. The ready PR is the hand-off: nothing comes after it.
