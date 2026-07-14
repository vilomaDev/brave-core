# Contextus CI/CD

## What's wired up

Two trigger workflows share one reusable build (`contextus-build-reusable.yml`):

- **`contextus-beta.yml`** -- runs on every PR opened/updated against
  `master`. Builds with `--channel beta` and publishes a **prerelease**
  GitHub release tagged `contextus-beta-pr<N>-<sha>`. Lets you get an
  installable build out of a change before it merges.
- **`contextus-release.yml`** -- runs on push to `master` (i.e. after
  a merge lands). Builds with `--channel release` and publishes a
  **full** GitHub release tagged `contextus-v<version>-<sha>`.

Both call into the shared `build` job, which runs brave-core's own
npm entrypoints -- nothing new invented here, just new triggers +
packaging around existing scripts:

```
npm run init                                          # gclient sync: pulls Chromium + deps
npm run build -- Release --channel <beta|release> --skip_signing
npm run create_dist -- Release --channel <beta|release> --skip_signing
```

`create_dist` is `build --target=create_dist` under the hood (see
`package.json`), so both steps share the same `--channel` flag
(`build/commands/scripts/commands.js:162`), which is what actually
selects between `BRANDING.beta` and `BRANDING` (release) -- the files
we already rebranded to Contextus. Channel selection is Brave's real
mechanism, not something bolted on.

Each run uploads the `.dmg` as a workflow artifact (14-day retention)
**and** publishes it as a GitHub release asset via `gh release create`.

## What it deliberately does NOT do

**Sign or notarize the build.** Brave's real release pipeline signs
with an Apple Developer ID (`MAC_TEAM_ID` in the BRANDING file used to
be Brave's real team ID, `KL8N8XSYF4` -- we replaced it with a
placeholder) and notarizes through Apple, using credentials that live
in Brave's private Jenkins infrastructure, not in any repo we can
clone. `--skip_signing` is passed explicitly. An unsigned build is
what "full CI/CD" can realistically mean here without those
credentials. Users installing it will need to right-click > Open past
Gatekeeper, or you provide your own signing identity and extend the
reusable workflow.

**Run on GitHub-hosted runners.** A Chromium checkout is ~30GB and a
Release build needs another ~60-100GB of scratch space; a clean build
commonly takes 4-12 hours. Standard GitHub-hosted runners give you
14GB of disk and a 6-hour job ceiling -- neither fits. Both pipelines
target `[self-hosted, macOS, contextus-builder]` instead.

**Real semantic versioning.** Tags append the upstream brave-core
`package.json` version + short SHA (`contextus-v1.94.65-abc1234`).
That's a unique, sortable identifier, not a Contextus-native version
scheme -- there isn't one yet.

## To actually make this run

1. Register a self-hosted runner on a Mac with real headroom (250GB+
   free disk, Xcode installed): repo Settings > Actions > Runners >
   New self-hosted runner, add the label `contextus-builder`.
2. Confirm Actions are enabled on `vilomaDev/brave-core` (org policy
   may have them off by default for forks) and that the default
   `GITHUB_TOKEN` has `contents: write` (needed for `gh release
   create` -- already requested via the `permissions:` block in the
   reusable workflow, but repo/org settings can still restrict it).
3. Open/update a PR against `master` -- that's the beta trigger.
   Merge it -- that's the release trigger.
4. First run of either pipeline will likely need iteration: we edited
   source without ever running a full `npm run init` locally (that
   alone is a multi-hour, tens-of-GB download -- out of scope for this
   session, see branch history), so the branding/icon edits and the
   `--channel`/`--skip_signing` flag usage are unverified against an
   actual compile. Expect to debug build breaks on the first real run.

## Known scope cuts (see branch commit history for why)

- Only the visible product-name strings were rebranded (window
  title, app menu, task manager, shortcuts, helper process name).
  The ~700 other prose mentions of "Brave" in `app/brave_strings.grd`
  (ToS text, crash-reporter copy, bookmark-limit dialogs, etc.), the
  equivalent strings in `brave_origin_strings.grd`, and the same
  patterns repeated across `components/*.grd`/`.grdp` were left
  alone -- that's a full-product copy pass, not a branding fix.
- Same soccer-ball artwork is reused across all release channels
  (stable/beta/dev/nightly/development) instead of per-channel
  badges.
- `branding_path_component` was left as `"brave"` -- we edited that
  brand's contents in place instead of adding a parallel `"contextus"`
  component, since the latter needs threading a new identifier through
  every `.gni`/plist/Android-manifest reference across the tree, which
  needs the full Chromium checkout to verify safely.
