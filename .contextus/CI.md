# Contextus CI/CD

## What's wired up

`.github/workflows/contextus-release.yml` triggers on every push to
`master` (plus manual `workflow_dispatch`) and runs the existing
brave-core npm build entrypoints:

```
npm run init                    # gclient sync: pulls Chromium + deps
npm run build -- -C Release     # compile
npm run create_dist -- -C Release   # produce a .dmg
```

then uploads the `.dmg` as a build artifact.

## What it deliberately does NOT do

**Sign or notarize the build.** Brave's real release pipeline signs
with an Apple Developer ID (`MAC_TEAM_ID` in the BRANDING file used to
be Brave's real team ID, `KL8N8XSYF4` -- we replaced it with a
placeholder) and notarizes through Apple, using credentials that live
in Brave's private Jenkins infrastructure, not in any repo we can
clone. An unsigned build is what "full CI/CD" can realistically mean
here without those credentials. Users installing it will need to
right-click > Open past Gatekeeper, or you provide your own signing
identity and extend the workflow.

**Run on GitHub-hosted runners.** A Chromium checkout is ~30GB and a
Release build needs another ~60-100GB of scratch space; a clean build
commonly takes 4-12 hours. Standard GitHub-hosted runners give you
14GB of disk and a 6-hour job ceiling -- neither fits. The workflow
targets `[self-hosted, macOS, contextus-builder]` instead.

## To actually make this run

1. Register a self-hosted runner on a Mac with real headroom (250GB+
   free disk, Xcode installed): repo Settings > Actions > Runners >
   New self-hosted runner, add the label `contextus-builder`.
2. Confirm Actions are enabled on `vilomaDev/brave-core` (org policy
   may have them off by default for forks).
3. Merge `contextus-rebrand` to `master` -- that's the trigger.
4. First run will likely need iteration: we edited source without
   ever running a full `npm run init` locally (that alone is a
   multi-hour, tens-of-GB download -- out of scope for this session,
   see branch history), so the branding/icon edits are unverified
   against an actual compile. Expect to debug build breaks on the
   first real CI run.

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
