[CmdletBinding()]
param(
    [string] $BlenderPath,
    [string] $BaseBlend,
    [string] $OutputRoot,
    [ValidateSet('A1', 'A2')] [string[]] $Palette = @('A1', 'A2'),
    [ValidateSet('AUTO','CPU','CUDA','OPTIX','HIP','ONEAPI','METAL')] [string] $Device = 'AUTO',
    [ValidateRange(4, 4096)] [int] $Samples = 16,
    [ValidateRange(0, 3600)] [int] $TimeLimit = 0,
    [string[]] $Views,
    [switch] $SmokeOnly,
    [switch] $ScenesOnly,
    [switch] $ReuseScenes,
    [switch] $OverwriteViews
)

$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
if (!$BlenderPath) {
    $portable = Join-Path $PSScriptRoot '../../../.local-tools/blender-5.3.1-windows-x64/blender.exe'
    $system = Get-Command blender.exe -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $portable) {
        $BlenderPath = $portable
    } elseif ($system) {
        $BlenderPath = $system.Source
    } else {
        $BlenderPath = & (Join-Path $PSScriptRoot 'Install-BlenderV9.ps1')
    }
}
$BlenderPath = (Resolve-Path -LiteralPath $BlenderPath).Path
$BaseBlend = if ($BaseBlend) { (Resolve-Path -LiteralPath $BaseBlend).Path } else { '' }
$OutputRoot = if ($OutputRoot) { [IO.Path]::GetFullPath($OutputRoot) } else { Join-Path $project 'output/interior-v9' }
$assets = Join-Path $project 'output/v9-assets'

function Invoke-CheckedBlender([string[]] $Arguments, [string] $Log) {
    & $BlenderPath --factory-startup --background @Arguments *> $Log
    if ($LASTEXITCODE -ne 0) {
        Get-Content -LiteralPath $Log -Tail 30
        throw "Blender exited with code $LASTEXITCODE. See $Log."
    }
}

Push-Location $project
try {
    $null = New-Item -ItemType Directory -Force -Path $OutputRoot
    if (!$ReuseScenes -or $SmokeOnly) {
        python tools/get_assets_v9.py $assets
        if ($LASTEXITCODE -ne 0) { throw 'V9 asset preparation failed.' }
        if (!$BaseBlend) {
            $BaseBlend = Join-Path $project 'output/v8-reference/preview.blend'
            if (!(Test-Path -LiteralPath $BaseBlend)) {
                $baseFolder = Split-Path $BaseBlend -Parent
                $null = New-Item -ItemType Directory -Force -Path $baseFolder
                $arch = Join-Path $baseFolder 'architecture.blend'
                Invoke-CheckedBlender @('--python-exit-code','1','--python','tools/build_room_v5.py','--',
                    '--preview','--long-risers','16','--output',$arch) (Join-Path $baseFolder 'architecture.log')
                Invoke-CheckedBlender @($arch,'--python-exit-code','1','--python','tools/build_interiors_v8.py','--',
                    '--variant','A','--scene-only','--output',$BaseBlend) (Join-Path $baseFolder 'interior.log')
            }
        }
    }

    $runner = @('--python-exit-code','1','--python','tools/build_interiors_v9.py','--')
    $quality = @('--device',$Device,'--samples',"$Samples",'--time-limit',"$TimeLimit")
    if ($SmokeOnly) {
        Invoke-CheckedBlender (@($BaseBlend) + $runner + $quality + @('--palette',$Palette[0],
            '--assets',$assets,'--output',$OutputRoot,'--smoke')) (Join-Path $OutputRoot 'smoke.log')
        return
    }
    foreach ($style in $Palette) {
        $target = Join-Path $OutputRoot $style
        $null = New-Item -ItemType Directory -Force -Path $target
        $scene = Join-Path $target 'interior.blend'
        if (!$ReuseScenes) {
            Write-Host "Building $style"
            Invoke-CheckedBlender (@($BaseBlend) + $runner + $quality + @('--palette',$style,
                '--assets',$assets,'--output',$target,'--scene-only')) (Join-Path $target 'build.log')
        }
        if (!$ScenesOnly) {
            Write-Host "Rendering $style"
            $render = @($scene) + $runner + $quality + @('--output',$target)
            if ($ReuseScenes -and !$OverwriteViews) { $render += '--skip-existing' }
            if ($Views.Count) { $render += @('--views') + $Views }
            Invoke-CheckedBlender $render (Join-Path $target 'render.log')
        }
    }
    if (!$ScenesOnly -and !$Views.Count -and $Palette.Count -eq 2) {
        python tools/compare_interiors_v9.py $OutputRoot
        if ($LASTEXITCODE -ne 0) { throw 'V9 comparison sheets could not be generated.' }
    }
} finally {
    Pop-Location
}
