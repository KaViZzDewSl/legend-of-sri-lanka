@echo off
rem Run once: lets this PC use the Cloudflare database, then asks for the admin password. Run again to change the password.
cd /d "%USERPROFILE%\.legend-deploy"
set WRANGLER_SEND_METRICS=false
set CLOUDFLARE_AUTH_USE_KEYRING=false
if "%1"=="password" goto pw
echo Step 1 of 2: a Cloudflare page opens in the browser. Press Allow there.
call node_modules\.bin\wrangler.cmd login --scopes account:read user:read pages:write d1:write workers_scripts:write
if errorlevel 1 goto bad
:pw
echo.
echo Step 2 of 2: the admin password.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0admin-password.ps1"
if errorlevel 1 goto bad
echo.
echo Putting it live, about a minute.
call node_modules\.bin\wrangler.cmd pages deploy live --project-name legendofsrilanka --branch main --commit-dirty=true
if errorlevel 1 goto bad
echo.
echo Done. Log in at https://legendofsrilanka.pages.dev/admin/
goto :eof
:bad
echo.
echo It stopped before the end. Tell Claude what is written above.
