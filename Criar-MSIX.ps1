param([string]$RuntimeFolder = '', [string]$OutputFolder = '')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!$RuntimeFolder) { $RuntimeFolder = Join-Path $PSScriptRoot 'python' }
if (!$OutputFolder) { $OutputFolder = Join-Path $PSScriptRoot 'dist\store' }
$RuntimeFolder = (Resolve-Path -LiteralPath $RuntimeFolder).Path
$py = Join-Path $RuntimeFolder 'python.exe'
if (!(Test-Path $py) -or !(Test-Path (Join-Path $RuntimeFolder 'pythonw.exe'))) { throw 'Runtime Python 3.12 x64 ausente. Use a pasta python completa ou o workflow MSIX.' }
$kit = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\bin'
$make = Get-ChildItem -LiteralPath $kit -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^10\.\d+\.\d+\.\d+$' -and (Test-Path (Join-Path $_.FullName 'x64\makeappx.exe')) } | Sort-Object { [version]$_.Name } -Descending | Select-Object -First 1
if (!$make) { throw 'Windows SDK com MakeAppx.exe nao encontrado. Use o GitHub Actions ou instale o Windows SDK.' }
$makeappx = Join-Path $make.FullName 'x64\makeappx.exe'
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if (!(Test-Path $csc)) { throw 'Compilador .NET Framework 4.x ausente.' }
$versionLine = Select-String -Path (Join-Path $PSScriptRoot 'common.py') -Pattern '^VERSION\s*=\s*"(\d+\.\d+\.\d+)"'
if (!$versionLine) { throw 'VERSION invalida.' }
$version = $versionLine.Matches[0].Groups[1].Value
$work = Join-Path ([IO.Path]::GetTempPath()) ('egc-msix-'+[guid]::NewGuid().ToString('N'))
$stage = Join-Path $work 'app'
New-Item -ItemType Directory -Path $work | Out-Null
try {
    & $py -I -B (Join-Path $PSScriptRoot 'store\preparar.py') --runtime $RuntimeFolder --stage $stage
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao preparar o pacote Store.' }
    & (Join-Path $stage 'python\python.exe') -I -B -c "import struct, minecraft_launcher_lib, tkinter; assert struct.calcsize('P') == 8; print('Runtime x64 OK')"
    if ($LASTEXITCODE -ne 0) { throw 'Runtime incompleto ou arquitetura incorreta.' }
    $metadata = Join-Path $work 'EGCAssemblyInfo.cs'
    @"
using System.Reflection;
[assembly: AssemblyTitle("EGC Launcher")]
[assembly: AssemblyProduct("EGC Launcher")]
[assembly: AssemblyCompany("EgcDEV")]
[assembly: AssemblyDescription("Independent Minecraft Java Edition community launcher")]
[assembly: AssemblyVersion("${version}.0")]
[assembly: AssemblyFileVersion("${version}.0")]
[assembly: AssemblyInformationalVersion("$version")]
"@ | Set-Content -LiteralPath $metadata -Encoding UTF8
    $native = Join-Path $stage 'native'
    $nexe = Join-Path $native 'EGC Launcher.exe'
    & $csc /nologo /target:winexe /platform:x64 /optimize+ "/win32manifest:$PSScriptRoot\asInvoker.manifest" "/win32icon:$PSScriptRoot\web\app.ico" "/out:$nexe" /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.Web.Extensions.dll "/r:$native\Microsoft.Web.WebView2.Core.dll" "/r:$native\Microsoft.Web.WebView2.WinForms.dll" "$PSScriptRoot\native\EGCNative.cs" $metadata
    if ($LASTEXITCODE -ne 0 -or !(Test-Path $nexe)) { throw 'Falha ao compilar janela WebView2.' }
    $entry = Join-Path $stage 'EGCStore.exe'
    & $csc /nologo /target:winexe /platform:x64 /optimize+ "/win32manifest:$PSScriptRoot\asInvoker.manifest" "/win32icon:$PSScriptRoot\web\app.ico" "/out:$entry" /r:System.dll /r:System.Windows.Forms.dll "$PSScriptRoot\store\StoreEntry.cs" $metadata
    if ($LASTEXITCODE -ne 0 -or !(Test-Path $entry)) { throw 'Falha ao compilar a entrada Store.' }
    New-Item -ItemType Directory -Path $OutputFolder -Force | Out-Null
    $out = Join-Path (Resolve-Path -LiteralPath $OutputFolder).Path "EGC-Launcher-Store-$version-x64.msix"
    if (Test-Path -LiteralPath $out) { throw "O arquivo ja existe: $out. Remova somente se for uma compilacao local nao publicada." }
    & $makeappx pack /d $stage /p $out
    if ($LASTEXITCODE -ne 0 -or !(Test-Path $out)) { throw 'MakeAppx falhou.' }
    $hash = (Get-FileHash -LiteralPath $out -Algorithm SHA256).Hash.ToLower()
    "$hash  $([IO.Path]::GetFileName($out))" | Set-Content -LiteralPath "$out.sha256" -Encoding ascii
    Write-Host "Pacote para Partner Center: $out"
    Write-Host 'Pacote nao assinado; a Store fara a assinatura apos certificacao. Nao distribua diretamente.'
} finally { if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force } }
