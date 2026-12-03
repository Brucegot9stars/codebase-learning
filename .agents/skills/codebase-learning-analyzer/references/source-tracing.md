# Trace Evidence Through a Repository

## Find the selected route

- For a service, locate bootstrap, route or event registration, then the configured handler. For a CLI, start with its entry command and argument dispatch. For a library, start at the exported surface and a real consumer or test. In a monorepo, find the package owning the operation before following shared packages.
- If a permitted graph exists, check that it covers the target tree and current changes where the tool exposes that information. Use it for candidate symbols and callers. Confirm the decisive registration, dispatch, and effect in local files. If the graph is stale, incomplete, or unavailable, read the relevant diff, manifests, exact symbols, and registration strings directly. Follow project rules for creating or refreshing indexes.
- Where dispatch is dynamic, find the registration key and its binding, loading condition, assembly or build inclusion, and runtime profile. Then find the actual implementation written into configuration or registered by a module. Keep any remaining dynamic edge unresolved and identify the file, fixture or observation that could resolve it.

## Spend reads where the answer could change

Start with the smallest relevant package and one representative path. Follow unrelated callers only when they share state, select a different implementation, or affect the claim. If a branch is outside the agreed scope, record the assumption and its consequence. For broad work checkpoint the path, confirmed claims, and unresolved dependencies before opening a new topic.

Trace edges from activation to effect. When documentation, a direct call, and a test tell different stories, check which revision, profile, and inputs each actually covers. A test asserting construction may leave startup or registration unverified. A route registration may support conditional reachability while leaving default deployment behavior unresolved.
