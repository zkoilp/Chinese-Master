$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
$v=(Get-Content windows/src/VERSION -Raw).Trim()
if($v -notmatch '^\d+\.\d+\.\d+$'){throw 'Invalid version'}
if($env:GITHUB_REF_TYPE -eq 'tag' -and $env:GITHUB_REF_NAME -ne "v$v"){throw 'Tag mismatch'}
if($env:CM_SIGNING_KEY){$privateKey=$env:CM_SIGNING_KEY;Remove-Item Env:CM_SIGNING_KEY}
New-Item -ItemType Directory out -Force|Out-Null
"[assembly: System.Reflection.AssemblyVersion(""$v.0"")]"|Set-Content out/version.cs
function Compile-App($name,$source){
 & "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /platform:x64 /codepage:65001 /r:System.Windows.Forms.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll /r:Microsoft.CSharp.dll ("/out:"+$name.Replace("/","\")) out\version.cs ($source.Replace("/","\")) @args
 if($LASTEXITCODE){throw 'Compile error'}
}
Compile-App 'windows/Chinese Master.exe' windows/src/Start.cs
Compile-App windows/Verify.exe tools/Verify.cs
$setup="Chinese-Master-$v-x64.exe"
& windows/runtime/python.exe -B tools/pack.py
if($LASTEXITCODE){throw 'Package error'}
Compile-App "out/$setup" tools/Setup.cs '/resource:out\payload.zip,payload.zip'
$hash=(Get-FileHash "out/$setup").Hash.ToLowerInvariant()
"$hash  $setup"|Set-Content "out/$setup.sha256" -Encoding utf8NoBOM
if($privateKey){
 $bytes=[Convert]::FromBase64String($privateKey)
} elseif(!$env:CI){
 $bytes=[Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes("$env:LOCALAPPDATA\ChineseMasterSigning\release.dpapi"),$null,'CurrentUser')
}else{throw 'Missing signing key'}
$rsa=[Security.Cryptography.RSA]::Create()
$rsa.ImportPkcs8PrivateKey($bytes,[ref]$null)
$sig=$rsa.SignData([IO.File]::ReadAllBytes("$pwd/out/$setup.sha256"),[Security.Cryptography.HashAlgorithmName]::SHA256,[Security.Cryptography.RSASignaturePadding]::Pkcs1)
[IO.File]::WriteAllBytes("$pwd/out/$setup.sig",$sig)
$rsa.Dispose()
$verify=Start-Process windows/Verify.exe -ArgumentList "out/$setup.sha256 out/$setup.sig" -PassThru -Wait -WindowStyle Hidden
if($verify.ExitCode){throw 'Signature error'}
Write-Host $setup $hash




