#!/bin/zsh
# View sheets of pages as the admin sees them (also works for disabled pages).
#   sheets.sh "<slug> <slug> ..." [widths, default "1280 768 390"]
# Output: v-<slug>-<width>.jpg in the work dir. Look at every sheet before you say a page is done.
set -e
HERE=${0:A:h}; B=$HERE/../../browser
[ -n "$1" ] || { echo 'usage: sheets.sh "<slug> ..." [widths]'; exit 2; }
SLUGS="$1" WIDTHS="${2:-1280 768 390}" node $B/run.js $HERE/controle/tall.js
${FR_PYTHON:-python3} $HERE/controle/montage.py
