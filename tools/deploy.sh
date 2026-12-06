#!/bin/sh
# Copies the firmware onto the Pico and restarts it.
cd "$(dirname "$0")/.." || exit 1
.venv/bin/mpremote fs cp firmware/*.py : + reset
