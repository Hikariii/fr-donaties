#!/bin/zsh
# Fill all text blocks of one page from a spec and save it as a CONCEPT (disabled) page.
#   page.sh "<page title>" <slug> <spec.json>
# Stops at the first step that refuses. About 1 minute per page. For a live page use save-live.js by hand.
set -e
HERE=${0:A:h}; B=$HERE/../../browser
TITLE="$1" SLUG=$2 node $B/run.js $HERE/pagina/open-edit.js | head -1
SPEC=$3 SLUG=$2 node $B/run.js $HERE/inhoud/fill.js
SLUG=$2 HEAD="$1" node $B/run.js $HERE/opslaan/save-concept.js
