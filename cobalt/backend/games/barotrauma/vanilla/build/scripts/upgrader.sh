#!/bin/bash

# Copyright (C) 2026 Artorias
# Author: Artorias
# Repository: https://github.com/artorias-developer/cobalt
# SPDX-License-Identifier: AGPL-3.0-or-later

set -um

STEAMCMD_LOG="/tmp/steamcmd_output.log"
MAX_ATTEMPTS=3

# The files Cobalt puts into a server: SteamCMD may replace them with the original ones.
SERVER_FILES_DIR="$INSTALLATION_DIR/server_files"
BACKUP_DIR="$SERVER_ROOT/.upgrade_backup"

function list_server_files() {
    (cd "$SERVER_FILES_DIR" && find . -type f -print0)
}

function restore_files() {
    if [ ! -d "$BACKUP_DIR" ]; then
        return
    fi

    while IFS= read -r -d '' file; do
        if [ ! -e "$BACKUP_DIR/$file" ]; then
            continue
        fi

        mkdir -p "$(dirname "$SERVER_ROOT/$file")" \
            && cp -a --remove-destination "$BACKUP_DIR/$file" "$SERVER_ROOT/$file" || {
                echo "Restoring files failed."
                exit 1
            }
    done < <(list_server_files)

    rm -rf "$BACKUP_DIR"
}

function save_files() {
    # Left by an upgrade that was killed before it could restore the files.
    restore_files

    rm -rf "$BACKUP_DIR.partial"
    mkdir "$BACKUP_DIR.partial" || exit 1

    while IFS= read -r -d '' file; do
        if [ ! -f "$SERVER_ROOT/$file" ]; then
            continue
        fi

        (cd "$SERVER_ROOT" && cp -a --parents "$file" "$BACKUP_DIR.partial/") || {
            echo "Saving files failed."
            exit 1
        }
    done < <(list_server_files)

    mv "$BACKUP_DIR.partial" "$BACKUP_DIR" || exit 1
}

function handle_stop() {
    for process_group in $(jobs -p); do
        kill -KILL -- "-$process_group" 2>/dev/null
    done

    wait
    restore_files
    exit 1
}

function run_steamcmd() {
    steamcmd.sh +@ShutdownOnFailedCommand 1 \
                +@sSteamCmdForcePlatformType linux \
                +force_install_dir "$SERVER_ROOT" \
                +login anonymous \
                +app_update "$APP_ID" validate \
                +quit 2>&1 | tee "$STEAMCMD_LOG" &

    # In the background, so a stop signal is handled at once.
    wait $!
}

function upgrade_succeeded() {
    grep -q "Success! App '${APP_ID}' fully installed." "$STEAMCMD_LOG"
}

function main() {
    trap handle_stop TERM INT

    save_files

    for i in $(seq 1 "$MAX_ATTEMPTS"); do
        run_steamcmd

        if upgrade_succeeded; then
            restore_files
            echo "Upgrade successful."
            rm -f "$STEAMCMD_LOG"
            exit 0
        fi

        echo "Attempt $i failed, retrying..."
        sleep 5
    done

    restore_files
    rm -f "$STEAMCMD_LOG"
    echo "All attempts failed."
    exit 1
}

main
