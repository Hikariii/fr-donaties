#!/bin/zsh
# Public status of pages: HTTP code, redirect target and whether the page is in the sitemap.
# A concept page must give 404. One request per 2 seconds.
#   status.sh <slug> [<slug> ...]
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
SM=$(curl -s -A "$UA" https://www.forerunner.nl/sitemap.xml)
for p in "$@"; do
  curl -s -o /dev/null -A "$UA" -w "$p %{http_code} %{redirect_url}" "https://www.forerunner.nl/$p"
  print -n " sitemap="; print -r -- "$SM" | grep -c "<loc>https://www.forerunner.nl/$p</loc>"
  sleep 2
done
