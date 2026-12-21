# ReinForce Workshop

## Exorcist — Calico

**By ReinForce** · Deadlock · Free · English

Exorcist gives Calico and Vesper a new look, with custom weapon and ability effects, HUD elements and post-match visuals.

[View GitHub Releases](https://github.com/Rein4orce/ReinForce-Workshop/releases)

Look for **Exorcist — Calico 1.0.0** or a later stable release. If there is no release with an `exorcist-calico.zip` asset, the skin is not available yet. GitHub's automatic **Source code** downloads contain the repository files.

**Manual installation is the supported distribution method.** The DMM source files are reserved for future testing. Native source installation and automatic updates have not been verified in a stable client.

## Manual installation

These instructions are for Windows and Steam. Use one copy of Exorcist at a time. Disable other Calico replacements and any mod that conflicts with the same HUD or effects. If a mod manager already controls your add-ons, avoid mixing managed and manual copies.

1. **Download and extract.** Under **Assets**, download `exorcist-calico.zip`. Extract it to a temporary folder. It should contain exactly one file, `exorcist-calico.vpk`. To verify the ZIP, run `Get-FileHash .\exorcist-calico.zip -Algorithm SHA256` in PowerShell in the download folder and compare it with the release notes.
2. **Find the game.** Close Deadlock. In the Steam Library, right-click **Deadlock → Manage → Browse local files**. Open `game\citadel`. Create an `addons` folder there if needed.
3. **Choose a free filename.** In File Explorer, enable **View → Show → File name extensions**. Rename the extracted VPK to an unused name from `pak01_dir.vpk` through `pak99_dir.vpk`. For example, if 01 and 02 are taken, use `pak03_dir.vpk` if it is free. Keep a note of your number for updates and removal.
4. **Copy the renamed VPK** directly into `game\citadel\addons`. Never overwrite another mod or any file in the parent `citadel` folder. Leave the ZIP outside the game.

### Enable add-ons

Open `game\citadel\gameinfo.gi` in a text editor. Find **FileSystem → SearchPaths**. If the two add-on entries below are already present in the correct order, skip the edit.

Back up `gameinfo.gi` outside the game folder before making changes. Insert only missing entries immediately above the existing `Write citadel` line. The relevant part should look like this:

```text
Game    citadel/addons
Mod     citadel
Write   citadel
```

Keep all other entries and the original filename. Do not duplicate `Write citadel`. If your file differs substantially or a manager controls these entries, stop and check the [current manual installation guide](https://deadlockmods.app/how-to-install-deadlock-mods) before editing.

Save, launch Deadlock and check Calico in the Sandbox. Updates and Steam file verification may reset the search paths. Check the current file again if the skin stops loading.

## Update

Close Deadlock. Download and verify the new ZIP. Move your previous Exorcist VPK outside the game folder as a backup. Install the new VPK using the same number. If you need to roll back, move the new file out and restore the previous copy. Keep only one version in `addons`.

## Remove

Close Deadlock and move only the Exorcist VPK you recorded out of `game\citadel\addons`. Launch the game to check that the original appearance has returned. Leave shared search paths in place if any other mod uses them. If you added entries solely for Exorcist and want to undo the edit, remove only the lines you added. Keep the existing `Write citadel` line and any changes made by later game updates.

## Support

[Report an issue](https://github.com/Rein4orce/ReinForce-Workshop/issues) with your game build, Exorcist version, other enabled mods and a screenshot if useful. Remove personal information from screenshots and logs.

Unofficial community project. Deadlock and Calico belong to Valve. This project is not affiliated with or endorsed by Valve.
