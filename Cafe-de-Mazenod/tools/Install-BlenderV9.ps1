[CmdletBinding()]
param(
    [string] $Directory = (Join-Path $PSScriptRoot '../../../.local-tools')
)

$ErrorActionPreference = 'Stop'
$file = 'blender-5.3.1-windows-x64.zip'
$release = 'https://download.blender.org/release/Blender5.3'
$Directory = [IO.Path]::GetFullPath($Directory)
$executable = Join-Path $Directory 'blender-5.3.1-windows-x64/blender.exe'
if (Test-Path -LiteralPath $executable -PathType Leaf) {
    return $executable
}

$null = New-Item -ItemType Directory -Force -Path $Directory
$archive = Join-Path $Directory $file
$checksumFile = curl.exe -fsSL "$release/blender-5.3.1.sha256"
if ($LASTEXITCODE -ne 0) { throw 'Official Blender checksum could not be downloaded.' }
$checksumLine = $checksumFile | Where-Object { $_ -match [regex]::Escape($file) }
$checksum = ($checksumLine -split 's+')[0]
if ($checksum -notmatch '^[a-fA-F0-9]{64}$') { throw 'Invalid Blender checksum.' }
if (!(Test-Path -LiteralPath $archive) -or
    (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $checksum) {
    curl.exe -fSL --retry 2 -o $archive "$release/$file"
    if ($LASTEXITCODE -ne 0) { throw 'Blender download failed.' }
}
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $checksum) {
    throw 'Blender ZIP checksum does not match the official release.'
}
tar.exe -xf $archive -C $Directory
if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $executable)) {
    throw 'Portable Blender extraction failed.'
}
return $executable
