param([string]$VcpkgRoot = $env:VCPKG_ROOT)
$ErrorActionPreference = 'Stop'
$Source = $PSScriptRoot
$VSWhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$VS = $null
if (Test-Path -LiteralPath $VSWhere) {
    $VS = & $VSWhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath | Select-Object -First 1
}
$CMakeCommand = Get-Command cmake.exe -ErrorAction SilentlyContinue
if ($CMakeCommand) { $CMake = $CMakeCommand.Source }
elseif ($VS) { $CMake = Join-Path $VS 'Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe' }
else { throw 'CMake / Visual Studio C++ toolchain not found.' }
if (-not (Test-Path -LiteralPath $CMake)) { throw 'CMake executable not found.' }
if (-not $VcpkgRoot) {
    $Vcpkg = Get-Command vcpkg.exe -ErrorAction SilentlyContinue
    if ($Vcpkg) { $VcpkgRoot = Split-Path -Parent $Vcpkg.Source }
    elseif ($VS) { $VcpkgRoot = Join-Path $VS 'VC\vcpkg' }
}
if (-not $VcpkgRoot) { throw 'Provide -VcpkgRoot pointing to an existing vcpkg installation.' }
$Toolchain = Join-Path $VcpkgRoot 'scripts\buildsystems\vcpkg.cmake'
if (-not (Test-Path -LiteralPath $Toolchain)) { throw "vcpkg toolchain not found at $Toolchain. No installation or game modifications performed." }
$Build = Join-Path $env:LOCALAPPDATA ('GZH\native-identity-win32-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
Write-Host 'Scope: first-party Identity Adapter ONLY; x86 Release; no game/engine build.'
& $CMake -S $Source -B $Build -G 'Visual Studio 17 2022' -A Win32 "-DCMAKE_TOOLCHAIN_FILE=$Toolchain" '-DVCPKG_TARGET_TRIPLET=x86-windows' '-DVCPKG_MANIFEST_MODE=ON'
if ($LASTEXITCODE -ne 0) { throw 'Adapter configure failed; stop. Do not expand to Engine build.' }
& $CMake --build $Build --config Release --target gzh_identity_client
if ($LASTEXITCODE -ne 0) { throw 'Adapter build failed; stop. Do not expand to Engine build.' }
$Library = Join-Path $Build 'Release\gzh_identity_client.lib'
if (-not (Test-Path -LiteralPath $Library)) { throw 'Expected adapter library not found.' }
Write-Host "[PASS] Windows x86 Identity Adapter built: $Library" -ForegroundColor Green
Write-Host 'Retail client unchanged. No native login or lobby acceptance implied.'
