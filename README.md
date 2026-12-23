# Katsebi random episode

Plays a random full-length video from the კაცები YouTube channel in an embedded player.

## Run

    cd /Users/teklaaivazashvili/Documents/katsebi-random

    python3 -m http.server 8765 --bind 127.0.0.1

Then open http://localhost:8765 - opening index.html as a file does not work, YouTube refuses to play on file:// pages.

## Update the video list

    python3 refresh.py

Rewrites videos.js from the channel's public uploads playlist (no API key). Shorts are left out.
