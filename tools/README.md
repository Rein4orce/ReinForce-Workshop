# Release maintenance

Use `manual.py` for the GitHub release. The native DMM source is dormant pending a stable-client integration test. The files `dmm-source.json`, `catalog.json`, `mods/` and `images/` stay independent of the manual release history. Keep the listing unavailable until separately approved.

Run commands from the repository root with Python 3.11 or later. No third-party Python packages are needed.

## Preflight

```powershell
python -B tools/workshop.py validate
python -B tools/test_workshop.py --fetch
```

The first test run downloads pinned examples and the checker from the [upstream DMM example](https://github.com/deadlock-mod-manager/deadlock-mod-manager/tree/410aa30a97ccce5b1712cc6e6b8c2fce9fb4af10/examples/mod-source). Node.js 24+ runs the upstream checker. Omit `--fetch` for subsequent offline runs. The tests use temporary directories and mock the release and push operations.

## Prepare locally

Select a standalone, play-tested VPK with approved redistribution rights. Obtain its SHA-256 from the approved build record. Put reviewed English and Russian notes in a UTF-8 text file outside Git. Keep the game and build source files untouched.

```powershell
$version = '1.0.0'
$vpk = Read-Host 'Approved VPK path'
$expected = Read-Host 'Approved VPK SHA-256'
$notes = Read-Host 'Release notes path'
python -B tools/manual.py prepare $version --vpk $vpk --sha256 $expected --notes $notes
python -B tools/manual.py check $version
```

Stop on any error. Review the files in `.work/manual/<version>/`. The ZIP must contain only `exorcist-calico.vpk`. Review the generated `release.md` and cross-check its exact ZIP size and SHA-256. The original VPK and the packed ZIP have different hashes. `release.json` is an internal record. No command in this procedure promotes the DMM catalog.

## Publication requires separate approval

1. Review the Git diff, author identity and asset permissions. Only after explicit push approval, publish the reviewed documentation and tools on `main`. Do not add `.work`, VPK files or ZIPs. The archived DMM push workflow requires an active DMM release and does not apply here.
2. After explicit release approval, open [GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases/new). Select the approved public commit on `main`. Follow the [v1.0.0 release](https://github.com/Rein4orce/ReinForce-Workshop/releases/tag/v1.0.0) format with a new version. Use `v<version>` as the tag and **Exorcist — Calico Skin v&lt;version&gt;** as the title. Paste the generated release.md and attach both exorcist-calico.zip and SHA256SUMS.txt. Verify both file digests, select Latest and leave Pre-release unchecked.
3. Alternatively, with GitHub CLI installed and authenticated separately, the command `python -B tools/manual.py publish $version --approve-asset-sha256 $zipHash` creates a public release. Set `$zipHash` to the approved ZIP digest first. This command checks the CLI account, remote tags, branch and working tree. Never run both publication methods.
4. After publication, set `$zipHash` to the approved ZIP digest and run `python -B tools/manual.py verify $version --approve-asset-sha256 $zipHash`. This downloads the entire asset without cookies, checks the redirect origins, size and digest, then records it in the local `.work/manual/history.json`. Also download SHA256SUMS.txt and compare it with the local copy. On failure, check the existing release before retrying verification. Do not create a duplicate release.

For updates, retain the local history and compare it with public GitHub tags before choosing a strictly increasing version. Never replace an asset under an existing tag. A fresh clone lacks local release history. Recover it from the publisher's retained records before preparing another release. Roll back by shipping an approved older build under a new version.

## Future DMM activation

After the stable client supports native sources, test enrollment, download, install, update and removal in an approved environment. Review the classification, metadata, media and change history separately. The manual history uses complete release records and can supply verified archive details for that review. The catalog must stay inactive until verification and approval. See the [DMM registry guide](https://docs.deadlockmods.app/developer-docs/build-a-mod-registry).
