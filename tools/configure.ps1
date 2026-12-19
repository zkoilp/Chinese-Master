param([string]$Cli='gh')
$ErrorActionPreference='Stop'
$bytes=[Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes("$env:LOCALAPPDATA\ChineseMasterSigning\release.dpapi"),$null,'CurrentUser')
try {
 [Convert]::ToBase64String($bytes) | & $Cli secret set CM_SIGNING_KEY --repo zkoilp/Chinese-Master
 if($LASTEXITCODE){throw 'GitHub Actions secret configuration failed'}
}finally{[Array]::Clear($bytes,0,$bytes.Length)}

