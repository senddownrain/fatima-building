[CmdletBinding()]
param(
    [string] $BlenderPath,
    [ValidateSet('smoke','preview','final','build')]
    [string] $Profile = 'final',
    [ValidateSet('auto','cpu')]
    [string] $Device = 'auto',
    [string] $OutputDir,
    [string] $Model,
    [string[]] $Views,
    [ValidateRange(0, 256)]
    [int] $Threads = 0
)

$ErrorActionPreference = 'Stop'
if (-not $BlenderPath) {
    $blenderCommand = Get-Command blender -ErrorAction SilentlyContinue
    if ($blenderCommand) {
        $BlenderPath = $blenderCommand.Source
    }
    else {
        $installation = Join-Path $env:ProgramFiles 'Blender Foundation'
        $BlenderPath = Get-ChildItem "$installation\Blender *\blender.exe" -File -ErrorAction SilentlyContinue |
            Sort-Object Name, DirectoryName -Descending |
            Select-Object -First 1 -ExpandProperty FullName
    }
}
if (-not $BlenderPath -or -not (Test-Path -LiteralPath $BlenderPath -PathType Leaf)) {
    throw 'Set -BlenderPath to the installed blender.exe.'
}
$cli = @('--background', '--factory-startup', '--python-exit-code', '1',
         '--python', (Join-Path $PSScriptRoot 'render_local.py'), '--',
         '--profile', $Profile, '--device', $Device, '--threads', "$Threads")
if ($OutputDir) { $cli += @('--output', $OutputDir) }
if ($Model) { $cli += @('--model', $Model) }
if ($Views) { $cli += @('--views') + $Views }
& $BlenderPath @cli
if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE." }
