# Guided Learning and Continuation

Use the developer's goal to choose a single opening route. Keep the first exercise small enough to finish in the time they gave.

| Developer goal | Start here | Completion signal |
|---|---|---|
| Understand the project | Pick one user-visible action and follow its entry to an observable result | Explain what enters the project, which component decides, and where the result appears |
| Take over a module | Find its public boundary, configuration and consumers, then one failure path and its nearest test | Identify the first place to read for a behavior change and the test that would catch a regression |
| Understand a specific behavior | Trace the exact question through the applicable runtime profile | Point to the condition that selects the observed result and explain what changes when it is false |
| Resume a previous study or understand a change | Reopen the previous route, compare revisions, and reread affected edges | Name the claims that still hold, the ones that changed, and the next unresolved question |

## Make the first route usable

1. Give the entry path and symbol before the larger module map. Choose the smallest concrete input that demonstrates the mechanism.
2. At each reading stop, say what to look for and pose a prediction when a branch, state change, or boundary is important. Explain framework terms when they first affect the trace.
3. Pair the exercise with an existing test, fixture, log, command, or source condition. Put the expected observation after the question so the developer can try first. Offer a read-only check when execution is unavailable or outside scope.
4. Use a single meaningful follow-up, such as tracing a failure that uses the same boundary. For a longer study, progress from representative flow to ownership boundaries, cross-cutting concerns, and design trade-offs.

## Pick up a saved study

When a developer wants to resume or refresh a study, read its summary, next reading step and relevant evidence rows first. Compare the recorded revision with the current revision and check local changes in the affected area. Paths alone are insufficient for change detection. Include the manifests, registrations, callers and tests that select the behavior even if the cited source file stayed unchanged.

- Reread evidence where a path or condition changed, or where the earlier report recorded uncommitted changes without an exact snapshot. Mark historical conclusions with their revision. If the old revision is unavailable, recheck the material claims in current source and record that the between-revision comparison is unavailable.
- For an unchanged anchor with changed callers, registration, config, or feature flags, re-evaluate the claim in its actual profile.
- When updating a saved report, record the revision, inspected scope and whether working-tree changes were included. Add the developer's next reading step and any unresolved question with a concrete check. Keep previous answers only to the extent they are still useful and supported.
