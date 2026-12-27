#!/bin/sh

# Copyright (C) 2026 Artorias
# Author: Artorias
# Repository: https://github.com/artorias-developer/cobalt
# SPDX-License-Identifier: AGPL-3.0-or-later

set -e

if [ -n "$REDIS_PASSWORD" ]; then
  exec redis-server --save "" --appendonly no --requirepass "$REDIS_PASSWORD"
else
  exec redis-server --save "" --appendonly no
fi
