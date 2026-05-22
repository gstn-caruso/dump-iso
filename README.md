# dump-iso

A macOS Finder Quick Action that writes `.iso` files directly to external disks — no app needed.

Right-click any `.iso` → **Quick Actions → Dump ISO to Disk** → pick a disk → done.

![macOS](https://img.shields.io/badge/macOS-12%2B-black?logo=apple&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

---

## What it looks like

```
Right-click ubuntu-24.04.iso
  └── Quick Actions
        └── Dump ISO to Disk  ← appears here
```

1. A picker shows all connected external disks with name and size
2. A confirmation dialog warns you before erasing anything
3. macOS asks for your admin password
4. `dd` writes the image directly to the raw disk

---

## Requirements

- macOS 12 Monterey or later
- Python 3 (pre-installed on macOS)
- An external disk (USB, SD card, etc.)

---

## Install

```bash
python3 install.py
```

That's it. The Quick Action is installed to `~/Library/Services/` and the Finder services menu is refreshed automatically.

If the option doesn't appear immediately, run:

```bash
killall Finder
```

---

## Uninstall

```bash
rm -rf ~/Library/Services/"Dump ISO to Disk.workflow"
killall Finder
```

---

## How it works

`install.py` programmatically builds an [Automator](https://support.apple.com/guide/automator/welcome/mac) Quick Action workflow bundle and places it in `~/Library/Services/`. The workflow contains a shell script that:

1. Calls `diskutil list external physical` to enumerate connected drives
2. Presents a native macOS picker dialog with disk labels and sizes
3. Asks for confirmation before any destructive action
4. Runs `diskutil unmountDisk` + `dd` with administrator privileges via `osascript`

No background process. No daemon. No permissions beyond what macOS already grants to Automator Quick Actions.

---

## Why not Disk Utility / Balena Etcher / etc.?

Those work great. This is for when you just want to right-click and go, without opening another app.

---

## License

MIT
