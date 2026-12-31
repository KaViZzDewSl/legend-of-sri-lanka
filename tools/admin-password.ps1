# asks for the admin password twice, checks its length, and hands it to Cloudflare. It is never shown or saved on this PC
param([string]$Exe = 'node_modules\.bin\wrangler.cmd', [string[]]$Rest = @('pages', 'secret', 'put', 'ADMIN_KEY', '--project-name', 'legendofsrilanka'), [scriptblock]$Ask = { param($t) Read-Host $t -AsSecureString })
function ConvertTo-Plain($s) { [Net.NetworkCredential]::new('', $s).Password }
while ($true) {
  $a = ConvertTo-Plain (& $Ask 'New admin password (12 characters or more)')
  if ($a.Length -lt 12) { Write-Host "That has $($a.Length) characters. It needs 12 or more. Try again." -ForegroundColor Yellow; continue }
  if ($a -ne $a.Trim() -or $a -match '[^\x20-\x7e]') { Write-Host 'Use English letters, numbers and signs, with no space at the start or end. Try again.' -ForegroundColor Yellow; continue }
  if ($a -cne (ConvertTo-Plain (& $Ask 'The same password again'))) { Write-Host 'The two are not the same. Try again.' -ForegroundColor Yellow; continue }
  break
}
$a | & $Exe @Rest
exit $LASTEXITCODE
