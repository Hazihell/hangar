---
name: tests
description: "Use when writing, changing or reviewing a test: where it goes, what makes it worth keeping, and the anti-patterns to name."
---

A test is worth keeping when it fails if the behaviour it names breaks, and only then.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [examples.md](examples.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Where a test goes

Each rule is tested once, at the lowest layer that owns it:

1. **Rules** (filters, ranking, payloads, validation, permissions, formatting, any decision) live in plain modules and are tested in Node with literal inputs and outputs: no DOM, no mocks. A rule you can only reach by rendering a page is in the wrong place: extract it first.
2. **Services** are tested against a real test database. A persisted row is part of what a service promises: read it back through the interface when one exists, and query it directly when none does (an audit log).
3. **Components** get a few tests for real interactions, with real UI atoms and providers and only the network faked. They prove the wiring, not the rules again.
4. **User journeys** get a few flows in a real browser. Layout, scrolling and geometry are proved there or by looking at the real app, never in jsdom.

The repo's own testing doc names its harnesses, fakes and commands.

## Rules

- **Red first.** A test for new behaviour or a bug fix fails before the change and passes after it.
- **One rule, one test.** A rule already proved at its owning layer is not proved again above it.
- **A removed or weakened assertion states its reason** in the commit, and the rule stays proved at its owning layer.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, verifies through a side channel (a raw query where the interface can read the result back), or asserts styling classes, markup or fake geometry. The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself, a value copied from the code's own output), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
