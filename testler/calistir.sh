#!/bin/sh
# Pedal çekirdeğini bilgisayarda derleyip dener.
set -e
cd "$(dirname "$0")"
cikti=$(mktemp -d)
trap 'rm -rf "$cikti"' EXIT
g++ -std=c++17 -Wall -Wextra -fsanitize=undefined cekirdek_test.cpp ../src/cekirdek/*.cpp -o "$cikti/test"
"$cikti/test"
