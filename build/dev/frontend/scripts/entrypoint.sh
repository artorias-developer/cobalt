#!/bin/sh

# Copyright (C) 2026 Artorias
# Author: Artorias
# Repository: https://github.com/artorias-developer/cobalt
# SPDX-License-Identifier: AGPL-3.0-or-later

set -e

: "${FRONTEND_PORT:?}"

cd /app/cobalt/frontend

npm install
exec npm run dev -- --port "$FRONTEND_PORT" --host