#!/bin/zsh
# Double-click to rebuild the site and open it in your browser.
cd "${0:A:h}" || exit 1
if python3 build.py; then open _site/index.html; else echo "\nFix the note above, then try again."; fi
