# Wendy's Dash for Linux and Steam Deck

**Download `WendysDash.desktop` for the easiest setup.** It opens the patcher's Apply/Undo dialogs directly. No commands, extraction, installer, or administrator password are needed for the normal Steam Deck flow. The launcher contains the same patcher as `WendysDash.sh` and works offline after downloading.

## Use on Steam Deck

1. Close Wendy Quest and switch to **Desktop Mode**.
2. Download **[WendysDash.desktop](https://github.com/TehLinkz/wendys-dash/releases/latest/download/WendysDash.desktop)**.
3. Open **Dolphin → Downloads**, then open **Wendy's Dash** / `WendysDash.desktop`. Approve the normal prompt to trust or run the downloaded launcher.
4. Check the automatically detected game folder and choose **Apply patch**. If the game isn't found, a folder picker opens.
5. Return to Gaming Mode and launch Wendy Quest normally. **Hold X to run; release it to walk.** Keyboard Shift also works.

If it opens as text or execution is disabled, right-click the file, open **Properties → Permissions**, enable **Is executable**, and open it again. Keep the filename ending in `.desktop`; if your browser added `.download`, remove that final extension. Launch the saved file from Dolphin rather than the browser's preview.

To undo, close the game and open the same launcher again. It offers **Undo patch** when the patch is installed. It recognizes patches made by the Windows application too. You can keep the launcher on your Desktop for later use.

## Other Linux systems and the shell-script option

The launcher uses Bash, the standard `base64` utility, Python 3, and KDialog or Zenity for dialogs. Standard Steam Deck Desktop Mode is the intended environment. Nothing is downloaded or installed when it runs, and it does not require .NET or extra Python packages.

`WendysDash.sh` remains available for users who prefer a shell script or need text prompts:

```sh
bash ~/Downloads/WendysDash.sh
```

## Find the game manually

In Steam's Desktop Mode library, open Wendy Quest's **Properties → Installed Files → Browse**. Choose that game folder, containing `package.nw`. An internal library typically uses:

```text
/home/deck/.local/share/Steam/steamapps/common/Wendy Quest
```

SD cards commonly mount under `/run/media/`. Select the actual game directory, not the Proton `compatdata` folder. Auto-detection checks internal, custom, SD-card, and Flatpak Steam libraries.

## Troubleshooting

- **No dialogs:** run `bash ~/Downloads/WendysDash.sh --terminal` for text prompts.
- **Python 3 missing:** the script stops without changing any files. Other Linux distributions need Python 3 installed; no extra Python packages are used.
- **Game running:** close Wendy Quest before applying or undoing. The script checks Proton/Wine process arguments too.
- **No change to X:** your Steam Input layout must send the normal gamepad X button. Steam file verification or a game update may remove the patch; rerun the script if it says it is ready to apply.

The script creates verified backups beside `package.nw/js/plugins/MapScene.js` and shows their locations after each change. Save files are never read or edited. A modified patch block or incompatible movement code is refused instead of overwritten.

## Command-line options

```sh
bash WendysDash.sh --game-dir "/path/to/Wendy Quest" --status
bash WendysDash.sh --game-dir "/path/to/Wendy Quest" --apply
bash WendysDash.sh --game-dir "/path/to/Wendy Quest" --undo
```

These explicit commands print their results directly and do not open dialogs. `--status` does not write anything.

## Testing

The script is tested through Bash on an Ubuntu CI runner using synthetic game files. Checks cover apply/undo, Windows patch compatibility, backups, conflicting edits, file locks, running-game guards, Steam library discovery, and dialog action/cancellation behavior. The generated launcher is validated with `desktop-file-validate` and launched through GLib's actual desktop-entry parser, with a substituted dialog command, to check detection, apply, exact undo, and the missing-Python error. **A physical Steam Deck and its trust prompt have not been tested yet.** The patcher does not establish the game's compatibility with a particular Proton version.

Run the tests on Linux with:

```sh
bash -n linux/WendysDash.sh
python3 linux/test_script.py
python3 linux/build_desktop.py
desktop-file-validate artifacts/WendysDash.desktop
/usr/bin/python3 linux/test_desktop.py
```

The launcher test requires `desktop-file-utils` and PyGObject/Gio on the development machine. These are test tools, not additional patcher dependencies. The app does not connect to the network or include any game files.

