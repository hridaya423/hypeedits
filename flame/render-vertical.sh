#!/bin/bash
# render-vertical.sh name [range ...] : the 1080x1920 cut, from a copy of the synced film with vertical.html as its page
cd "$(dirname "$0")"; ssh -S none win-pc 'cat > /d/aivideo-flame/vertical.html' < vertical.html
ssh -S none win-pc 'cd /d/aivideo-flame && mkdir -p filmv && cp -ru film/. filmv/ && cp vertical.html filmv/index.html && grep -o "data-width=.[0-9]*" filmv/index.html'
FILM=filmv ./render.sh "$@"
