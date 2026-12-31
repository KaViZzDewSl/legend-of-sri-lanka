@echo off
rem Run once: lets this PC also put small server programs (Workers) on the game's Cloudflare account. Needed for the online relay.
cd /d "%USERPROFILE%\.legend-deploy"
set WRANGLER_SEND_METRICS=false
set WRANGLER_HIDE_BANNER=true
set CLOUDFLARE_AUTH_USE_KEYRING=false
echo A Cloudflare page opens in the browser. Use the same login as before and press Allow there.
call node_modules\.bin\wrangler.cmd login --scopes account:read user:read pages:write d1:write workers_scripts:write
if errorlevel 1 goto bad
echo.
echo Done. Go back to Claude and say it is done.
goto :eof
:bad
echo.
echo It stopped before the end. Tell Claude what is written above.
