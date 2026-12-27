#!/bin/sh

# Copyright (C) 2026 Artorias
# Author: Artorias
# Repository: https://github.com/artorias-developer/cobalt
# SPDX-License-Identifier: AGPL-3.0-or-later

set -e

echo "$(date '+%Y-%m-%d %H:%M:%S') INFO Running migrations..."
make a:u

echo "$(date '+%Y-%m-%d %H:%M:%S') INFO Starting application..."
exec python /app/cobalt/backend/main.py