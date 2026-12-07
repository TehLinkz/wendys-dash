"""Build a self-contained KDE/GNOME launcher from the existing Linux patcher."""
import argparse
import base64
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build(destination):
    script = (ROOT / "linux/WendysDash.sh").read_bytes()
    if b"\r" in script:
        raise ValueError("The Linux script must use LF line endings.")
    encoded = base64.b64encode(script).decode("ascii")
    # No download, temporary executable, path substitution, or automatic patching.
    # The ordinary Apply/Undo interface runs only after the user launches this file.
    command = '/bin/bash -o pipefail -c "echo ' + encoded + ' | base64 --decode | /bin/bash"'
    content = "\n".join([
        "[Desktop Entry]",
        "Version=1.0",
        "Type=Application",
        "Name=Wendy's Dash",
        "Comment=Add or remove hold-X-to-run controls for Wendy Quest",
        "Icon=input-gaming",
        "Terminal=false",
        "StartupNotify=false",
        "Categories=Game;",
        "TryExec=/bin/bash",
        "Exec=" + command,
        "X-WendysDash-Version=1.1.1",
        "X-WendysDash-ScriptSHA256=" + hashlib.sha256(script).hexdigest(),
        "",
    ])
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content.encode("utf-8"))
    destination.chmod(0o755)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/WendysDash.desktop")
    args = parser.parse_args()
    result = build(args.output)
    print("Built " + str(result) + " (" + str(result.stat().st_size) + " bytes)")

