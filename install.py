#!/usr/bin/env python3
"""
Installs "Dump ISO to Disk" as a Finder Quick Action.
Right-click any .iso → Quick Actions → Dump ISO to Disk
"""

import plistlib
import os
import pathlib
import uuid
import subprocess

SHELL_SCRIPT = r"""
ISO_FILE="$1"

case "${ISO_FILE##*.}" in
    iso|ISO) ;;
    *)
        osascript -e 'display alert "Not an ISO file" message "Select a .iso file first." as warning'
        exit 1
        ;;
esac

ISO_NAME=$(basename "$ISO_FILE")

# Collect external physical disks
declare -a DISK_LABELS
declare -a DISK_PATHS

while IFS= read -r disk; do
    [[ -z "$disk" ]] && continue
    info=$(diskutil info "$disk" 2>/dev/null)
    name=$(awk -F': ' '/Device \/ Media Name/{gsub(/^ +/,"",$2); print $2}' <<< "$info")
    size=$(awk -F': ' '/Disk Size/{print $2}' <<< "$info" | grep -oE '[0-9.]+ GB' | head -1)
    label="${disk}  —  ${name:-Unknown}${size:+  (${size})}"
    DISK_LABELS+=("$label")
    DISK_PATHS+=("$disk")
done < <(diskutil list external physical 2>/dev/null | awk '/^\/dev\/disk/{print $1}')

if [[ ${#DISK_PATHS[@]} -eq 0 ]]; then
    osascript -e 'display alert "No external disks found" message "Plug in a USB drive and try again." as warning'
    exit 1
fi

# Build AppleScript list literal
list_literal=$(printf '"%s", ' "${DISK_LABELS[@]}")
list_literal="{${list_literal%, }}"

CHOSEN=$(osascript <<APPLESCRIPT
set opts to $list_literal
set sel to choose from list opts with prompt "Write \"${ISO_NAME}\" to:" without multiple selections allowed
if sel is false then return ""
return item 1 of sel
APPLESCRIPT
)

[[ -z "$CHOSEN" ]] && exit 0

TARGET=$(awk '{print $1}' <<< "$CHOSEN")
RAW_TARGET="/dev/r${TARGET#/dev/}"

CONFIRMED=$(osascript -e "button returned of (display dialog \"⚠️  This will COMPLETELY ERASE ${TARGET}.

Write ${ISO_NAME} to ${TARGET}?\" buttons {\"Cancel\", \"Write\"} default button \"Cancel\" with icon caution)")

[[ "$CONFIRMED" != "Write" ]] && exit 0

osascript -e "do shell script \"diskutil unmountDisk '${TARGET}' && dd if='${ISO_FILE}' of='${RAW_TARGET}' bs=4m\" with administrator privileges"
"""

def build_workflow():
    return {
        'AMApplicationBuild': '521',
        'AMApplicationVersion': '2.10',
        'AMDocumentVersion': '2',
        'actions': [{
            'action': {
                'AMAccepts': {
                    'Container': 'List',
                    'Optional': True,
                    'Types': ['com.apple.cocoa.path']
                },
                'AMActionVersion': '2.0.3',
                'AMApplication': ['Finder'],
                'AMParameterProperties': {
                    'COMMAND_STRING': {},
                    'CheckedForUserDefaultShell': {},
                    'inputMethod': {},
                    'shell': {},
                    'source': {}
                },
                'AMProvides': {
                    'Container': 'List',
                    'Types': ['com.apple.cocoa.path']
                },
                'ActionBundlePath': '/System/Library/Automator/Run Shell Script.action',
                'ActionName': 'Run Shell Script',
                'ActionParameters': {
                    'COMMAND_STRING': SHELL_SCRIPT,
                    'CheckedForUserDefaultShell': True,
                    'inputMethod': 1,
                    'shell': '/bin/bash',
                    'source': ''
                },
                'BundleIdentifier': 'com.apple.RunShellScript',
                'CFBundleVersion': '2.0.3',
                'CanShowSelectedItemsWhenRun': False,
                'CanShowWhenRun': True,
                'Category': ['AMCategoryUtilities'],
                'Class Name': 'RunShellScriptAction',
                'InputUUID': str(uuid.uuid4()).upper(),
                'Keywords': ['Shell', 'Script', 'Command', 'Run', 'Unix'],
                'OutputUUID': str(uuid.uuid4()).upper(),
                'UUID': str(uuid.uuid4()).upper(),
                'UnlocalizedApplications': ['Automator'],
                'arguments': {
                    '0': {'default value': 0, 'name': 'inputMethod', 'required': '0', 'type': '0', 'uuid': '0'},
                    '1': {'default value': {}, 'name': 'source', 'required': '0', 'type': '0', 'uuid': '1'},
                    '2': {'default value': '', 'name': 'COMMAND_STRING', 'required': '0', 'type': '0', 'uuid': '2'},
                    '3': {'default value': '/bin/sh', 'name': 'shell', 'required': '0', 'type': '0', 'uuid': '3'}
                },
                'isViewVisible': True,
                'location': '309.000000:253.000000',
                'nibPath': '/System/Library/Automator/Run Shell Script.action/Contents/Resources/English.lproj/main.nib'
            }
        }],
        'connectors': {},
        'workflowMetaData': {
            'serviceApplicationBundleID': 'com.apple.finder',
            'serviceInputTypeIdentifier': 'com.apple.Automator.fileSystemObject',
            'serviceOutputTypeIdentifier': 'com.apple.Automator.nothing',
            'serviceProcessesInput': 0,
            'workflowTypeIdentifier': 'com.apple.Automator.servicesMenu'
        }
    }


def main():
    dest = pathlib.Path.home() / 'Library/Services/Dump ISO to Disk.workflow/Contents'
    dest.mkdir(parents=True, exist_ok=True)

    wflow_path = dest / 'document.wflow'
    with open(wflow_path, 'wb') as f:
        plistlib.dump(build_workflow(), f, fmt=plistlib.FMT_XML)

    print(f"Installed: {dest.parent}")

    # Refresh the services/Quick Actions cache
    result = subprocess.run(
        ['/System/Library/CoreServices/pbs', '-update'],
        capture_output=True
    )
    if result.returncode == 0:
        print("Services menu refreshed.")
    else:
        print("Note: run 'killall Finder' if the action doesn't appear immediately.")

    print()
    print("Usage: right-click any .iso file → Quick Actions → Dump ISO to Disk")
    print("       A picker shows all connected external disks.")
    print("       Asks for your password before writing (uses dd).")


if __name__ == '__main__':
    main()
