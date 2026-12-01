# Lifecycle and Reachability Decision Guide

Use this guide when classifying important files and symbols during workflow step 4. It exists to prevent two recurring errors: treating file existence as evidence of active use, and treating "no static callers" as proof of dead code.

## Contents

- Two independent dimensions
- Signal strength table
- Decision procedure
- Dead-code guardrails
- Conflict resolution and uncertainty

## Two independent dimensions

Record both columns separately in `evidence-index.md`:

- **Lifecycle**: the declared or inferred state of the code — `active`, `test-only`, `compatibility/legacy`, `experimental`, `generated`, `deprecated`, `dead/unreferenced`, `uncertain`.
- **Reachability**: whether current code paths can execute it — `active`, `conditional`, `test-only`, `generated`, `unresolved`.

Deprecated code may still be reachable. Code with no static callers may still be reached through reflection, plugins, configuration, dependency injection, serialization, or external consumers. When a dynamic path cannot be ruled out, use `uncertain` lifecycle and `unresolved` reachability; do not delete or downgrade the finding.

## Signal strength table

| Strength | Signal | Typical interpretation |
|---|---|---|
| Strong | Runtime entry point, route registration, DI registration, build inclusion | Active in the inspected configuration |
| Strong | Deprecation annotation, removal notice in changelog, replacement migration doc | Deprecated, possibly still active |
| Medium | Static import / direct caller | Reachable within the checked scope |
| Medium | Test-only reference | Test-only |
| Medium | Generated-file header, codegen manifest entry | Generated |
| Weak | File name, directory name, comment, TODO | Signal only; never sufficient alone |

Label confidence as `confirmed` for strong signals, `inferred` for medium signals, and `needs validation` for weak signals.

## Decision procedure

1. Check strong signals first: runtime entries, registrations, build manifests, deprecation markers.
2. Follow static callers transitively; record the concrete caller chain as evidence.
3. Check test references to distinguish production use from test-only use.
4. Check version-control history for recent introduction, removal, or replacement.
5. Check configuration keys, feature flags, plugin loading, and reflection patterns.
6. Assign lifecycle and reachability independently; do not derive one from the other.
7. If evidence is weak or conflicting, assign `uncertain` / `unresolved` and list what would resolve it.

## Dead-code guardrails

Before labeling anything `dead/unreferenced`, check every applicable item below. If any item cannot be excluded, downgrade to `uncertain`:

- String-based or reflective references (class names, method names, dynamic dispatch)
- Dependency injection container registration or service discovery
- Router, handler, command, CLI, or job registration tables
- Plugin, extension, or module loading by configuration
- Serialization/deserialization targets and ORM mappings
- Test fixtures and test-only entry points
- Build scripts, codegen templates, and generated manifests
- Configuration files and environment-driven feature flags
- Public API or library surface consumed by external projects
- Feature-flag retirement or staged rollout paths

Never delete code during classification. `dead/unreferenced` means "no reference found within the inspected scope", not "safe to remove".

## Conflict resolution and uncertainty

- Preserve both sides of a dispute: keep reachability evidence and deprecation evidence in separate columns.
- Prefer source evidence over reviewer opinion; when reviewers disagree, the lead agent reconciles against the files.
- State the search scope and tools used when a claim is based on absence; an index miss is not proof.
- Record the unresolved dynamic path explicitly so a later runtime check can settle it.
