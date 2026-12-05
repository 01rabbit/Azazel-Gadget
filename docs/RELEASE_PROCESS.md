# Release Process

This document defines the standard release flow for Azazel-Gadget, aligned with Azazel-Edge operational style.

## Versioning and tags

- Tag format: `vMAJOR.MINOR.PATCH` (example: `v0.1.0`)
- Release title format: `Azazel-Gadget vX.Y.Z`
- Default release type: non-draft, non-prerelease unless explicitly required

## Required pre-release checks

Before creating a tag/release:

```bash
python -m unittest discover -s tests -v
```

CI expectations:

- `CI Tests` workflow is green on target commit
- README guard checks are green:
  - local link/image path validity in `README.md` and `README_ja.md`
  - fenced code block balance

## Release note style

Use the same structure style as Azazel-Edge release notes:

1. `Theme`
2. `Highlights`
3. `Scope boundaries`
4. `Validation checklist (release candidate)`

Claims in release notes must be:

- repository-verifiable
- bounded (no autonomous/complete protection claims)
- explicit about what changed vs what did not

## Release sequence

1. Confirm working tree is clean.
2. Confirm tests/CI pass.
3. Update docs as needed:
   - `docs/CHANGELOG.md`
   - release notes document (for example `docs/RELEASE_NOTES_vX.Y.Z.md`)
4. Create and push tag:

```bash
git tag vX.Y.Z
git push origin vX.Y.Z
```

5. Create GitHub release:

```bash
gh release create vX.Y.Z \
  --title "Azazel-Gadget vX.Y.Z" \
  --notes-file docs/RELEASE_NOTES_vX.Y.Z.md
```

## Verify Stardos Stencil delivery

The e-paper status renderer `py/azazel_epd.py` loads Stardos from `fonts/`
in the same source tree. Gadget's installer registers the service and launchers
and leaves that font in place. The standard release ships the GitHub-generated
source archives with `fonts/StardosStencilBold-9mzn.ttf` and
`fonts/StardosStencil-OFL.txt` side by side. The bundled pair matches the [original Stardos v1.000 source and
OFL](https://github.com/google/fonts/tree/90abd17b4f97671435798b6147b698aa9087612f/ofl/stardosstencil).
The Pages workflow uploads only `docs/`.

CI checks the exact Stardos bytes in a Git source export and rejects the
retired ICBM and Tamanegi bytes at any path. For a new release, download
and unpack the tagged GitHub source archive and run
`python3 tests/test_stardos_delivery.py` in the extracted source tree. Record
the release commit, the archive URL and SHA-256, and the result. Historical
archives remain subject to separate review.

## Verify e-paper glyph delivery

The six PNGs under `icons/epd/` are original graphics created for Gadget from
geometric pixel masks. The [generator](../tools/rebuild_epd_icons.py) is the
editable source and uses only the Python standard library. The generator and
its outputs use the repository's [MIT license](../LICENSE).

Run `python3 tools/rebuild_epd_icons.py --check` from the unpacked release
archive. CI uses this command on a Git source export to verify the new PNG
bytes and reject the exact retired bytes at any path.

## Post-release checks

- Verify release URL and artifact visibility on GitHub.
- Verify README badges reflect new release tag.
- Ensure changelog and release notes remain consistent.
