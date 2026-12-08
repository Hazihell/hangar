### Review

**You own the verdict on a change you did not write in this session. Prove what is wrong, fix what the request covers, report the rest.**

Distinct from Opening a PR, which ships your own work, and Babysit, which answers a PR's CI and threads.

1. Frame the change. Read the diff from its merge base with the base branch, through the working tree, plus its commits and PR description. State its intent per the **in-your-own-words** skill and name the data shape it changes.
2. Run the **no-comments** skill over the diff, before you edit anything. It spawns Comment Sicko for a reader who did not write the code, so do not strip comments yourself first and treat a clean grep as the pass.
3. Run the **interrogate** skill when the change has a design a reviewer could contest, such as shared mutable state, a new API or config surface, or a choice between data shapes. Otherwise say in the reply why nothing is contested.
4. Fix the proven findings the request covers. A fix that crosses a function boundary runs the **architect** skill first, and the code goes to a subagent as in the Feature playbook's step 4. Leave every other finding as a finding.
5. Verify each fix on the matching surface, and run the repo's checks on the result.
6. Run **Opening a PR** only when the user asked for the PR.

**Reply:** the intent, each finding with the run that proves it, what you fixed and how you verified it, what Comment Sicko deleted, and what you left open.
