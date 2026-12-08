# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# This stack runs Claude models only, each at effort `high` at most: no Gemini or other vendor, never `xhigh` or `max`.
# A value is `<model> <effort>`, the Agent tool's `model` and `effort`. `inherit-parent` or `auto`: the role runs on the parent chat model (omit `model` and spawn `general-purpose`). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large, every effort capped at high
feature, refactoring: opus high
bug-fix: opus high
perf-issue: opus high
hillclimb: opus high
judgment and prose: opus high
arena runners: fable high, opus high, inherit-parent
arena cross-judge pool: fable high, opus high
swarm workers: opus high
interrogate reviewers: fable high, opus high, inherit-parent
