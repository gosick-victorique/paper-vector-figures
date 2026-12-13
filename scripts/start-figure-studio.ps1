$ErrorActionPreference = 'Stop'
$figureRoot = Split-Path -Parent $PSScriptRoot
$figureWorkbench = Join-Path $figureRoot 'workbench'
$figureElectron = Join-Path $figureWorkbench 'node_modules\electron\dist\electron.exe'

try {
    $figureNode = (Get-Command node.exe -ErrorAction SilentlyContinue).Source
    if (-not $figureNode) {
        throw 'Node.js 22.13.0 or later is required. Install Node.js, then open Figure Studio again.'
    }
    $figureVersion = & $figureNode --version
    if ($LASTEXITCODE -ne 0 -or [version]($figureVersion.TrimStart('v')) -lt [version]'22.13.0') {
        throw 'Node.js 22.13.0 or later is required. Update Node.js, then open Figure Studio again.'
    }

    Push-Location -LiteralPath $figureWorkbench
    try {
        $figurePackage = Get-Content -LiteralPath 'package.json' -Raw | ConvertFrom-Json
        $figureDependencies = @($figurePackage.dependencies.PSObject.Properties.Name) + 'electron'
        $figureMissing = @($figureDependencies | Where-Object {
            -not (Test-Path -LiteralPath (Join-Path 'node_modules' "$_/package.json"))
        })
        if ($figureMissing.Count -gt 0 -or -not (Test-Path -LiteralPath $figureElectron)) {
            $figureNpm = Join-Path (Split-Path -Parent $figureNode) 'npm.cmd'
            if (-not (Test-Path -LiteralPath $figureNpm)) {
                $figureNpm = (Get-Command npm.cmd -ErrorAction SilentlyContinue).Source
            }
            if (-not $figureNpm) { throw 'npm is missing. Reinstall Node.js, then open Figure Studio again.' }
            Write-Host 'Installing Figure Studio dependencies. The first launch requires internet access...'
            & $figureNpm ci --include=dev
            if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Check the output above and try again.' }
            if (-not (Test-Path -LiteralPath $figureElectron)) { throw 'Electron is missing after installation. Check npm install scripts and try again.' }
        }

        Write-Host 'Preparing Figure Studio...'
        $env:FIGURE_SKILL_PATH = $figureRoot
        & $figureNode (Join-Path $figureWorkbench 'desktop\prepare.cjs')
        if ($LASTEXITCODE -ne 0) { throw 'Figure Studio preparation failed. Check the output above and try again.' }

        # Electron must open its desktop window even when launched from a Node-based tool.
        Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
        Start-Process -FilePath $figureElectron -ArgumentList ('"' + $figureWorkbench + '"') -WorkingDirectory $figureWorkbench | Out-Null
    }
    finally {
        Pop-Location
    }
}
catch {
    Write-Host ("Figure Studio could not start: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
