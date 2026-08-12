#!/bin/sh
set -eu

STOCK_SHA256="0d6f136cb120cf3b2de26d5c4d7f255604fdbf4b9442af5ba55419b95b89aa82"
OUTPUT_SHA256="741cda7f3d20da274e100eb3e554043228087664675783e5509c201de14469ba"

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <Robin5.00> <alpha4.xdelta> <output.ROM>" >&2
    exit 2
fi

stock=$1
patch=$2
output=$3

command -v xdelta3 >/dev/null 2>&1 || {
    echo "xdelta3 is required." >&2
    exit 1
}

hash_file() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | awk '{print $1}'
    else
        shasum -a 256 "$1" | awk '{print $1}'
    fi
}

actual_stock=$(hash_file "$stock")
if [ "$actual_stock" != "$STOCK_SHA256" ]; then
    echo "Refusing input: Robin5.00 SHA256 does not match." >&2
    exit 1
fi

xdelta3 -d -s "$stock" "$patch" "$output"
actual_output=$(hash_file "$output")
if [ "$actual_output" != "$OUTPUT_SHA256" ]; then
    echo "Output verification failed; do not flash it." >&2
    exit 1
fi

echo "Alpha 4 reconstructed and verified: $output"
echo "WARNING: this image has not been validated on hardware and may brick a board."
