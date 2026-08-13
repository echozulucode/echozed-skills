#!/usr/bin/env pwsh

param(
    [string]$DocsDir = "docs"
)

$ErrorActionPreference = "Stop"

function Assert-PathExists {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Missing required path: $Path"
    }
}

function Get-Frontmatter {
    param([string]$Path)

    $Content = Get-Content -Raw -LiteralPath $Path
    $Match = [regex]::Match($Content, "(?s)^---\r?\n(.*?)\r?\n---")
    if (-not $Match.Success) {
        throw "Missing YAML frontmatter in $Path"
    }

    $Data = ConvertFrom-Yaml -Yaml $Match.Groups[1].Value
    if (-not $Data) {
        throw "Invalid YAML frontmatter in $Path"
    }

    return $Data
}

Assert-PathExists -Path $DocsDir

$IndexPath = Join-Path $DocsDir "index.yaml"
$PlanPath = Join-Path $DocsDir "plan.md"
$StatusPath = Join-Path $DocsDir "status.md"
$ResearchPath = Join-Path $DocsDir "research.md"

Assert-PathExists -Path $IndexPath
Assert-PathExists -Path $PlanPath
Assert-PathExists -Path $StatusPath
Assert-PathExists -Path $ResearchPath

$Index = ConvertFrom-Yaml -Yaml (Get-Content -Raw -LiteralPath $IndexPath)
$PlanMeta = Get-Frontmatter -Path $PlanPath
$StatusMeta = Get-Frontmatter -Path $StatusPath
$ResearchMeta = Get-Frontmatter -Path $ResearchPath

if (-not $Index.docs) {
    throw "index.yaml is missing the docs list."
}

$IndexedFiles = @($Index.docs | ForEach-Object { $_.file })
foreach ($Required in @("docs/plan.md", "docs/status.md", "docs/research.md")) {
    if ($IndexedFiles -notcontains $Required) {
        throw "index.yaml is missing required entry: $Required"
    }
}

if ($PlanMeta.type -ne "plan") {
    throw "plan.md frontmatter type must be 'plan'."
}

if ($StatusMeta.type -ne "status") {
    throw "status.md frontmatter type must be 'status'."
}

if ($ResearchMeta.type -ne "research") {
    throw "research.md frontmatter type must be 'research'."
}

$IssuesPath = Join-Path $DocsDir "issues.yaml"
if (Test-Path -LiteralPath $IssuesPath) {
    $Issues = ConvertFrom-Yaml -Yaml (Get-Content -Raw -LiteralPath $IssuesPath)
    if (-not $Issues.issues) {
        throw "issues.yaml must contain an issues list."
    }

    foreach ($Issue in $Issues.issues) {
        foreach ($Field in @("id", "title", "observed", "expected", "trace_link", "status", "next_action", "history")) {
            if (-not $Issue.$Field) {
                throw "Issue is missing required field '$Field'."
            }
        }
    }

    if ($IndexedFiles -notcontains "docs/issues.yaml") {
        throw "index.yaml is missing docs/issues.yaml."
    }
}

$LessonsPath = Join-Path $DocsDir "lessons.yaml"
if ((Test-Path -LiteralPath $LessonsPath) -and ($IndexedFiles -notcontains "docs/lessons.yaml")) {
    throw "index.yaml is missing docs/lessons.yaml."
}

$RequirementsPath = Join-Path $DocsDir "requirements.md"
if ((Test-Path -LiteralPath $RequirementsPath) -and ($IndexedFiles -notcontains "docs/requirements.md")) {
    throw "index.yaml is missing docs/requirements.md."
}

Write-Host "Project docs look valid."
