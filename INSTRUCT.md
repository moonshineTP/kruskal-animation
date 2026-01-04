instruct.md
Kruskal Animation App
Context, Style, and Implementation Guidance

==================================================

Purpose

This document sets the development context, goals, and coding style
for the Kruskal Animation App.

It defines how agents should think, write code, and evaluate tradeoffs.
It does not define module responsibilities. Those are specified in AGENTS.md.

==================================================

Project Context

This project is an educational visualization tool for Kruskal’s
Minimum Spanning Tree algorithm.

The primary goal is clarity of algorithmic behavior.
Visual fidelity exists to support understanding, not to entertain.

The project is not performance critical.
Correctness, determinism, and debuggability take priority.

==================================================

Development Goals

1. Make every algorithmic step explicit and inspectable.
2. Ensure all visual changes correspond to real algorithmic state.
3. Allow controlled experimentation with DSU strategies.
4. Support replay, stepping, and rollback without inconsistency.
5. Keep the codebase readable for students and educators.

==================================================

Language and Tooling

Language:
- Python 3.x

Static analysis and linting:
- pylint
- basedpyright

All code must pass both linters with no errors.
Warnings should be minimized and justified if present.

Type hints are mandatory for all public methods and data structures.

==================================================

General Coding Style

- Favor explicit code over clever code.
- Prefer readability over brevity.
- Avoid implicit side effects.
- Do not rely on global mutable state.

Naming:
- Classes use PascalCase.
- Functions and methods use snake_case.
- Constants use UPPER_SNAKE_CASE.

==================================================

Type System and Annotations

- All public APIs must be fully typed.
- Internal helper functions should be typed when non trivial.
- Use Optional, Literal, and Union where semantics matter.
- Avoid Any unless strictly necessary and documented.

basedpyright must run in strict mode.

==================================================

State Management

- Algorithm state must be immutable once exposed.
- All mutations must occur in clearly defined transitions.
- State snapshots must be deep copies or structurally safe.

Rollback and replay must not depend on recomputation shortcuts.

==================================================

Error Handling

- Fail fast on invalid state.
- Use assertions for internal invariants.
- Use exceptions for invalid user input or configuration.

Do not silently recover from inconsistent state.

==================================================

Rendering and Timing

- Rendering code must never mutate algorithm state.
- Timing must not affect correctness.
- Frame rate fluctuations must not change algorithm behavior.

==================================================

DSU Strategy Switching

- Strategy changes must affect only future operations.
- Existing parent pointers and sizes must remain valid.
- No implicit tree restructuring is allowed.

==================================================

Testing Expectations

- Core algorithm logic should be testable without pygame.
- DSU behavior must be verifiable independently.
- Deterministic runs must produce identical state sequences.

==================================================

Documentation

- Public classes and methods must have docstrings.
- Docstrings should describe intent and invariants, not implementation.
- Inline comments should explain why, not what.

==================================================

What This Project Is Not

- Not a high performance graph library.
- Not a general purpose visualization framework.
- Not an automated proof of correctness.

==================================================

Summary

Write code that a student can read, step through, and trust.

If a choice exists between elegance and clarity, choose clarity.
If a choice exists between speed and correctness, choose correctness.

This document defines expectations for style and intent.
Follow AGENTS.md for structural boundaries.
