[CmdletBinding()]
param(
    [string] $BlenderPath,
    [string] $BaseBlend,
    [string] $OutputRoot,
    [ValidateRange(4,128)] [int] $Samples = 10,
    [ValidateRange(0,600)] [int] $TimeLimit = 44,
    [string[]] $Views,
    [switch] $SmokeOnly,
    [switch] $ScenesOnly,
    [switch] $Rebuild
)

$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
if (!$BlenderPath) {
    $portable = Join-Path $PSScriptRoot '../../../.local-tools/blender-5.3.1-windows-x64/blender.exe'
    if (Test-Path -LiteralPath $portable -PathType Leaf) {
        $BlenderPath = $portable
    } else {
        $BlenderPath = (Get-Command blender.exe -ErrorAction Stop).Source
    }
}
$BlenderPath = (Resolve-Path -LiteralPath $BlenderPath).Path
$BaseBlend = if ($BaseBlend) { (Resolve-Path -LiteralPath $BaseBlend).Path } else {
    Join-Path $project 'output/interior-v9/A2/interior.blend'
}
$OutputRoot = if ($OutputRoot) {
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputRoot)
} else {
    Join-Path $project 'output/interior-v9-continuation'
}
$null = New-Item -ItemType Directory -Force -Path $OutputRoot
$scene = Join-Path $OutputRoot 'Maison-de-Mazenod-V9-Continuation.blend'
$common = @('--python-exit-code','1','--python',(Join-Path $PSScriptRoot 'build_interior_v9_continuation.py'),
    '--','--output',$OutputRoot,'--samples',"$Samples",'--time-limit',"$TimeLimit")

function Invoke-Blender([string] $InputScene, [string[]] $Extra, [string] $LogName) {
    $log = Join-Path $OutputRoot $LogName
    & $BlenderPath --factory-startup --background $InputScene @common @Extra *> $log
    if ($LASTEXITCODE -ne 0) {
        Get-Content -LiteralPath $log -Tail 30
        throw "Blender exited with code $LASTEXITCODE. See $log."
    }
}

if ($Rebuild -or !(Test-Path -LiteralPath $scene -PathType Leaf)) {
    if (!(Test-Path -LiteralPath $BaseBlend -PathType Leaf)) {
        throw "The saved V9 A2 scene is required. Set -BaseBlend to that file."
    }
    Invoke-Blender $BaseBlend @('--build') 'build.log'
}
if ($SmokeOnly) {
    Invoke-Blender $scene @('--smoke') 'smoke.log'
} elseif (!$ScenesOnly) {
    $select = if ($Views.Count) { @('--only') + @($Views) } else { @() }
    Invoke-Blender $scene @($select) 'render.log'
    if (!$Views.Count) {
        python (Join-Path $PSScriptRoot 'compare_interior_v9_continuation.py') $OutputRoot
        if ($LASTEXITCODE -ne 0) { throw 'Comparison sheets could not be generated.' }
    }
}
