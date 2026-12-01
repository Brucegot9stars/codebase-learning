# Version Management

## Version source of truth

The distributable Skill version is declared in:

```text
.agents/skills/codebase-learning-analyzer/SKILL.md
```

Use the YAML field:

```yaml
metadata:
  version: MAJOR.MINOR.PATCH
```

The repository version, `CHANGELOG.md`, Git tag, GitHub Release, and SkillHub publication must refer to the same version. Do not maintain a second independent version file unless a packaging system requires it.

## Semantic Versioning

Use [Semantic Versioning 2.0.0](https://semver.org/):

- **MAJOR**: incompatible behavior, output contract, invocation behavior, or removal of a supported capability.
- **MINOR**: backward-compatible capability, report section, analysis mode, evidence field, or workflow improvement.
- **PATCH**: backward-compatible correction, wording clarification, validation fix, documentation fix, or small quality improvement.

A change to the report schema should be treated as a public interface change. If existing consumers need to change, use a MAJOR release; if new fields are additive and old reports remain valid, use MINOR.

## Release flow

1. Make the change on a branch.
2. Update the version in `SKILL.md` according to SemVer.
3. Move the relevant `Unreleased` entries in `CHANGELOG.md` under the new version and date.
4. Update README or `docs/` when user-visible behavior changes.
5. Run the Skill validator and repository documentation checks.
6. Review the diff for secrets, private data, generated output, and accidental target-project files.
7. Commit with a release-oriented message, for example:

   ```text
   release: v1.1.0
   ```

8. Create an annotated Git tag matching the version:

   ```powershell
   git tag -a v1.1.0 -m "Release v1.1.0"
   git push origin main --follow-tags
   ```

9. Create the GitHub Release from the tag and include the matching changelog section.
10. Publish the same version to SkillHub. SkillHub assigns the server-side publication version; verify the returned version and status rather than claiming publication from a local tag alone.

GitHub and SkillHub are separate release channels. A GitHub tag does not publish to SkillHub, and a SkillHub upload does not create a GitHub tag.

## Release checklist

- [ ] `SKILL.md` version is updated
- [ ] `CHANGELOG.md` has the matching version and release notes
- [ ] README and usage docs describe the current behavior
- [ ] Skill validator passes
- [ ] All reference links resolve
- [ ] No secrets, private data, or generated analysis output is included
- [ ] Seven-round review protocol remains intact for workflow changes
- [ ] Git commit exists
- [ ] Annotated Git tag matches `SKILL.md`
- [ ] GitHub Release notes match `CHANGELOG.md`
- [ ] SkillHub upload returned the intended version
- [ ] SkillHub scan/review status was checked and reported accurately

## Pre-release versions

For unreleased testing, use SemVer pre-release identifiers such as `1.1.0-rc.1`. Do not overwrite a published version. Promote a release candidate by creating a new final version after validation.
