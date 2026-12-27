#!/bin/sh
# Use the native app next to this launcher. No shell evaluation of arguments.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
exec "$root/DNSProxy.app/Contents/MacOS/DNSProxy" "$@"
