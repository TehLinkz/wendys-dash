# Wendy's Dash

A small Windows and Linux utility that adds **hold-to-run controls** to Wendy Quest. Hold **X** on an Xbox controller or **Shift** on a keyboard to move at twice the normal walking speed. Release to walk again.

An unofficial community project. Not affiliated with or endorsed by Wendy's or the game's creators.

## Use the patcher

1. Download [`WendyQuestDashPatcher.exe`](https://github.com/TehLinkz/wendys-dash/releases/latest/download/WendyQuestDashPatcher.exe) from [Releases](https://github.com/TehLinkz/wendys-dash/releases). A ZIP with usage notes and a checksum is also available.
2. Close Wendy Quest and open `WendyQuestDashPatcher.exe`.
3. Confirm the detected game folder, or select it with **Browse**. Choose the folder containing `WendyQuest.exe` and `package.nw`.
4. Click **Apply patch**, then start the game normally through Steam.

To remove the change, close the game, reopen the patcher, and click **Undo patch**.

The application runs locally. It has no installer, telemetry, or network requests.

## Linux and Steam Deck

For the easiest setup, download **[WendysDash.desktop](https://github.com/TehLinkz/wendys-dash/releases/latest/download/WendysDash.desktop)** in Steam Deck's Desktop Mode. Open the downloaded file in Dolphin, approve the normal launch prompt, and choose **Apply patch**. It contains the patcher: no commands, extraction, installer, or additional download is needed. Open it again to undo.

The original [`WendysDash.sh`](https://github.com/TehLinkz/wendys-dash/releases/latest/download/WendysDash.sh) is still available for other Linux setups and terminal use. Both use the same patch format and automatic Steam-library detection, including SD cards. They use system Python 3 and KDialog/Zenity for dialogs. No .NET bundle or extra Python packages are needed.

A small archive with the launcher, script, and instructions is also available on Releases. Development builds are available as **WendysDash-linux** artifacts on [Actions](https://github.com/TehLinkz/wendys-dash/actions). See [the Steam Deck guide](docs/STEAM_DECK.md) for setup steps and troubleshooting. Automated tests run on Ubuntu; physical Steam Deck testing is still needed.

## Features

- Steam library detection and manual folder selection.
- Clear installed, ready, running-game, and unsupported-version states.
- Content-verified backups before applying or undoing a patch.
- Repeat installs do not stack the speed increase.
- Undo removes the patch while preserving unrelated changes before its block.
- A local activity window shows results and backup locations.
- Save files are never read or modified.

## Requirements and compatibility

Windows with **.NET Framework 4.8 or newer**, plus an installed copy of the Windows Steam version of Wendy Quest. See Microsoft's [.NET Framework installation guide](https://learn.microsoft.com/en-us/dotnet/framework/install/) for runtime details.

The patcher checks the RPG Maker movement signatures and expected game layout before writing. Installation and exact undo were verified against two locally available map-plugin builds; this does not guarantee compatibility with every future update or other gameplay mod. Controller behavior uses the standard Xbox gamepad mapping. A custom Steam Input layout may need to send the normal X button.

Steam updates or file verification can replace modified game files. If the app subsequently shows **Ready to patch**, reapply it. If it reports unsupported code or a modified patch block, it stops without changing the file.

## What changes

The game already maps Xbox X to its native `shift` action, but its map plugin disables dashing. The patcher appends a small, marked override to:

```text
package.nw/js/plugins/MapScene.js
```

The override maps X to `shift` and returns the engine's existing `_dashing` state from `Game_Player.prototype.isDashing`. The native movement code supplies the speed increase and normal movement restrictions. Keyboard Shift works through the same path. Existing engine behavior for click-to-move also applies.

Backups remain beside `MapScene.js`, with a content hash in the filename. Apply backups use `MapScene.js.before-hold-x-run-<hash>.bak`; undo operations also back up the patched file. The patcher never silently replaces a backup with different contents. The activity window gives the exact path.

If manual recovery is needed, close the game and copy the desired backup over `MapScene.js`. Steam's file verification can also restore distributed game files, but may remove other local modifications.

## Build on Windows

No NuGet packages or SDK downloads are needed for the script build. On a Windows machine with .NET Framework 4.8 installed, run this from the repository folder:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Test -Package
```

The build script uses the Windows .NET Framework C# compiler, builds the GUI, runs the checks, and creates the release ZIP in `artifacts/`. The execution-policy override applies only to this process.

Alternatively, open `WendysDash.sln` in Visual Studio with the **.NET desktop development** workload and **.NET Framework 4.8 targeting pack**, then build Release. Windows source code stays compatible with C# 5 so the script build works without a separate SDK. The Linux shell script does not need building; see [the Linux testing instructions](docs/STEAM_DECK.md#testing).

For UI development, after running `build.ps1 -Test`, launch:

```powershell
.\artifacts\WendysDash.Tests.exe --ui
```

This opens the real form against a temporary synthetic game folder. Its process check is stubbed only in the test harness; it does not modify an installed game.

## Validation

The dependency-free check runner covers apply and exact undo; duplicate operations; UTF-8 and BOM preservation; preservation of unrelated edits; both common newline styles; modified or duplicate patch markers; corrupt-backup protection; running-game checks; incompatible layouts; an existing inline modification; and files locked by another writer. Test fixtures contain synthetic code and are removed after the run.

GitHub Actions builds the Windows app and tests the Linux script and desktop launcher on pushes and pull requests. It uploads downloadable packages for both platforms. Linux checks also verify compatibility with the Windows patch format. The launcher is generated from the script by `linux/build_desktop.py`; it embeds the exact script bytes and makes no network requests. The build workflow has read-only repository access. Separate version-specific publishing workflows promote verified builds to Releases, with checksums checked before publication. Those releases show **github-actions** as the publisher. The workflows use the official [checkout](https://github.com/actions/checkout) and [upload-artifact](https://github.com/actions/upload-artifact) actions.

## Publishing a release

1. Push this source tree to your repository.
2. Run `build.ps1 -Test -Package`, or download the successful build artifact from Actions.
3. Create a release manually or use a version-specific publishing workflow. Keep `WendyQuestDashPatcher.exe` directly downloadable for Windows users. Attach `WendysDash.desktop`, `WendysDash.sh`, `WendysDash-1.1.1-linux.tar.gz`, and `SHA256SUMS-linux.txt` for Linux users.
4. Use [`docs/RELEASE_NOTES_1.1.1.md`](docs/RELEASE_NOTES_1.1.1.md) for the current release description.

The binary is unsigned. A public publisher can add Authenticode signing with their own certificate. The source and release package contain no game code or assets.

## License

[MIT](LICENSE), covering this patcher and its original icon. Wendy Quest and its associated names and assets belong to their respective owners.
