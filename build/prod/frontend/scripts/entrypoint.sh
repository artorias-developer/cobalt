#!/bin/sh

# Copyright (C) 2026 Artorias
# Author: Artorias
# Repository: https://github.com/artorias-developer/cobalt
# SPDX-License-Identifier: AGPL-3.0-or-later

set -e

DIST_DIR="/frontend-dist"
FINGERPRINT_FILE="$DIST_DIR/.fingerprint"

# Changes with the sources, the dependencies, the Node.js version and the base path.
get_fingerprint() {
    {
        node --version
        echo "$APP_BASE_URL"
        find . \( -path ./node_modules -o -path ./dist \) -prune -o -type f -print0 | sort -z | xargs -0 sha256sum
    } | sha256sum | cut -d " " -f 1
}

cd /app

FINGERPRINT=$(get_fingerprint)

if [ -f "$DIST_DIR/index.html" ] && [ "$(cat "$FINGERPRINT_FILE" 2>/dev/null)" = "$FINGERPRINT" ]; then
    echo "The frontend has not changed, the existing build is used."
    exit 0
fi

npm run build

# Written last: an interrupted copy leaves no fingerprint, so the next start builds again.
rm -f "$FINGERPRINT_FILE"
rm -rf "$DIST_DIR"/*
cp -r dist/. "$DIST_DIR/"
echo "$FINGERPRINT" > "$FINGERPRINT_FILE"
