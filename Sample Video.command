#!/bin/bash
# Double click in Finder: saves the code on GitHub and starts the one minute test film. Takes about an hour.
cd "$(dirname "$0")" || exit 1
PY=".venv-login/bin/python"
if ! "$PY" -c "import requests, dotenv" 2>/dev/null; then
  echo "Python taiyar nahi hai. README.md ka setup wala hissa ek baar chalayein."
  read -r -p "Band karne ke liye Enter dabayein "
  exit 1
fi
git push origin main || echo "GitHub par code nahi gaya, sample phir bhi banega."
# caffeinate: the Mac does not go to sleep while the film is being made
if caffeinate -i "$PY" cloud.py smoke; then
  echo
  echo "Sample video taiyar hai. Link Telegram par aaya hai."
else
  echo
  echo "Sample video nahi bana. Upar ka message copy karke bhejein."
fi
read -r -p "Band karne ke liye Enter dabayein "
