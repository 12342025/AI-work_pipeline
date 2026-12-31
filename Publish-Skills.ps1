# Run from any directory. This file lives in the target checkout.
[CmdletBinding()]
param(
    [string]$Repository = $PSScriptRoot,
    [string]$Python,
    [string]$SkillsRoot,
    [switch]$IncludeShowcase,
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'

try {
    $repo = (Resolve-Path -LiteralPath $Repository).Path
    $publisher = Join-Path $repo 'tools/publish_skills.py'
    if (-not (Test-Path -LiteralPath $publisher -PathType Leaf)) {
        throw 'Cannot find tools/publish_skills.py in the target repository.'
    }

    if (-not $Python) {
        $Python = git -C $repo config --local --get skillPublisher.python
    }
    $candidates = if ($Python) { @($Python) } else { @('py', 'python', 'python3') }
    $interpreter = $null
    foreach ($candidate in $candidates) {
        $command = Get-Command -Name $candidate -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($command -and $command.Source -notmatch '[/\\]WindowsApps[/\\]') {
            & $command.Source -c 'import sys; raise SystemExit(sys.version_info < (3, 10))'
            if ($LASTEXITCODE -eq 0) {
                $interpreter = $command.Source
                break
            }
        }
    }
    if (-not $interpreter) {
        throw 'Python 3.10+ is required. Supply -Python or set the local Git key skillPublisher.python.'
    }

    $publishArgs = @($publisher, '--repo', $repo)
    if ($IncludeShowcase) {
        $publishArgs += '--include-showcase'
    }
    if ($SkillsRoot) {
        $publishArgs += @('--source', $SkillsRoot)
    }
    if (-not $CheckOnly) {
        $publishArgs += '--push'
    }

    $direct = git -C $repo config --local --get --bool skillPublisher.direct
    $previousParameters = $env:GIT_CONFIG_PARAMETERS
    try {
        if ($direct -eq 'true') {
            # Command-scope Git setting, inherited through Git's config parameters.
            $env:GIT_CONFIG_PARAMETERS = ("$previousParameters " + "'http.proxy='").Trim()
        }
        & $interpreter @publishArgs
        $result = $LASTEXITCODE
    }
    finally {
        if ($direct -eq 'true') {
            $env:GIT_CONFIG_PARAMETERS = $previousParameters
        }
    }
    exit $result
}
catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
