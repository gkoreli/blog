#!/usr/bin/env bash
# Run in a clean temporary directory so a rejected build cannot reuse a binary.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)/text.rs
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"

# Set VERUS to an absolute path when the Verus launcher is outside PATH.
verify() {
    "${VERUS:-verus}" --compile "$@"
}

cp "$src" original.rs
sed 's/if b < 32 || b == 127 {/if b < 32 {/' "$src" > ignored_del.rs
sed 's/ || b == 127//g' "$src" > wrong_contract.rs

verify original.rs
./original | tee original.out
grep -Fxq 'whole=1, split=1' original.out

status=0
verify ignored_del.rs > rejected.out 2>&1 || status=$?
cat rejected.out
test "$status" = 1
grep -q 'invariant not satisfied at end of loop body' rejected.out

verify wrong_contract.rs
./wrong_contract | tee wrong_contract.out
grep -Fxq 'whole=3, split=3' wrong_contract.out
