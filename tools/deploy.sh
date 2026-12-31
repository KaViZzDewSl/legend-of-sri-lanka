#!/bin/bash
# bash tools/deploy.sh preview|main : puts the packed zip on Cloudflare Pages (login is kept by wrangler in ~/.legend-deploy)
set -e -o pipefail; cd "$(dirname "$0")/.."; D=~/.legend-deploy; [ "$1" = preview ] || [ "$1" = main ] || { echo "say preview or main"; exit 1; }
rm -rf "$D/site"; mkdir "$D/site"; python -c "import zipfile,os;z=zipfile.ZipFile('rana-bima-host.zip');assert z.testzip() is None;z.extractall(os.path.expanduser('~/.legend-deploy/site'))"
[ -f server/wrangler.toml ] && cp server/wrangler.toml "$D/"; cd "$D"; WRANGLER_SEND_METRICS=false WRANGLER_HIDE_BANNER=true CLOUDFLARE_AUTH_USE_KEYRING=false ./node_modules/.bin/wrangler pages deploy site --project-name legendofsrilanka --branch "$1" --commit-dirty=true 2>&1 | tail -3
# the live copy, sent again by admin-setup.cmd when the password changes
if [ "$1" = main ]; then rm -rf live; cp -r site live; fi
