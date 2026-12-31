#!/bin/bash
# bash tools/db-setup.sh : once, after tools/admin-setup.cmd. Makes the two D1 databases (live and test), their tables and server/wrangler.toml
set -e; cd "$(dirname "$0")/.."; R="$(pwd -W 2>/dev/null || pwd)"; cd ~/.legend-deploy; export WRANGLER_SEND_METRICS=false WRANGLER_HIDE_BANNER=true CLOUDFLARE_AUTH_USE_KEYRING=false; W=./node_modules/.bin/wrangler
id() { $W d1 list --json | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const x=JSON.parse(s.slice(s.indexOf('['))).find(d=>d.name==='$1');console.log(x?x.uuid:'')})"; }
for n in legend-live legend-test; do [ -n "$(id $n)" ] || $W d1 create $n --location apac > /dev/null; done
cat > "$R/server/wrangler.toml" <<T
name = "legendofsrilanka"
pages_build_output_dir = "site"
compatibility_date = "2026-12-01"

[[env.production.d1_databases]]
binding = "DB"
database_name = "legend-live"
database_id = "$(id legend-live)"

[[env.preview.d1_databases]]
binding = "DB"
database_name = "legend-test"
database_id = "$(id legend-test)"
T
cp "$R/server/wrangler.toml" .
$W d1 execute legend-live --env production --remote --file "$R/server/schema.sql" -y | tail -2; $W d1 execute legend-test --env preview --remote --file "$R/server/schema.sql" -y | tail -2
