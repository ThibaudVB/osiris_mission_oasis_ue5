param([switch]$BuildOnly)

$ErrorActionPreference = 'Stop'
$projectFile = Join-Path $PSScriptRoot 'osiris_mission_oasis.uproject'
$engineVersion = (Get-Content -LiteralPath $projectFile -Raw | ConvertFrom-Json).EngineAssociation
$engineRoot = $env:OSIRIS_UE_ROOT
if (-not $engineRoot) {
    $engineRoot = Join-Path ${env:ProgramFiles} "Epic Games/UE_$engineVersion"
}
$buildScript = Join-Path $engineRoot 'Engine/Build/BatchFiles/Build.bat'
$editorExe = Join-Path $engineRoot 'Engine/Binaries/Win64/UnrealEditor.exe'
if (-not (Test-Path -LiteralPath $buildScript) -or -not (Test-Path -LiteralPath $editorExe)) {
    throw "Unreal Engine $engineVersion introuvable. Definir OSIRIS_UE_ROOT vers son dossier UE_$engineVersion."
}
if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) {
    throw 'Fermer Unreal Editor avant de recompiler, puis relancer ce fichier.'
}
$logDir = Join-Path $PSScriptRoot 'Saved/Logs'
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
Push-Location $PSScriptRoot
try {
    & $buildScript osiris_mission_oasisEditor Win64 Development "-Project=$projectFile" -WaitMutex -NoEngineChanges -NoHotReloadFromIDE "-Log=$logDir/BuildLauncherWindows.log"
    if ($LASTEXITCODE -ne 0) {
        throw "Compilation echouee (code $LASTEXITCODE). Voir Saved/Logs/BuildLauncherWindows.log."
    }
    if (-not $BuildOnly) {
        Start-Process -FilePath $editorExe -ArgumentList @("`"$projectFile`"", '-NoSplash')
    }
} finally {
    Pop-Location
}
