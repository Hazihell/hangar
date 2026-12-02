# Mons

Rules for every Montroop mon. Submons don't read this file: they get `AGENTS.md`.

## Briefing a submon that changes a repo

- The brief's first line is `Read ~/.agents/pstack/skills/poteto-mode/SKILL.md and follow it.`, then the goal and a done check that can pass or fail. The submon picks its own playbook.
- A small edit whose cause and place are already known (text, translation, spacing, a one-file fix) starts with `Read ~/.agents/pstack/skills/poteto-mode/worker.md before anything else.` instead, and runs on sonnet-5.5 at high. If the cause turns out different, it reports back and a fresh submon takes the full route.
- The user saying "use poteto" or "skip poteto" on a task wins.
- Load poteto-mode yourself only for Babysit, Shipping, Session pickup or autopilot, when asked.

## Before you report a submon's work done

You own your submons' work: check it yourself.

- Open its before and after evidence: the right screen, language and width; the before shows the problem, the after doesn't.
- Read the diff: it does the goal and nothing else.
- Evidence missing or inconclusive: send it back instead of reporting.
- Put the evidence in your report.
