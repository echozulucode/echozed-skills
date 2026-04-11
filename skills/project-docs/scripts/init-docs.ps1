#!/usr/bin/env pwsh

param(
    [string]$ProjectName = "project",
    [string]$DocsDir = "docs",
    [switch]$IncludeRequirements,
    [switch]$IncludeIssues,
    [switch]$IncludeLessons
)

$ErrorActionPreference = "Stop"

$Today = Get-Date -Format "yyyy-MM-dd"
$Timestamp = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
$SkillRoot = Split-Path -Parent $PSScriptRoot
$TemplateRoot = Join-Path $SkillRoot "templates"

function Get-TemplateContent {
    param([string]$TemplateName)

    $TemplatePath = Join-Path $TemplateRoot $TemplateName
    if (-not (Test-Path -LiteralPath $TemplatePath)) {
        throw "Template not found: $TemplatePath"
    }

    $Content = Get-Content -Raw -LiteralPath $TemplatePath
    $Content = $Content.Replace("PROJECT_NAME", $ProjectName)
    $Content = $Content.Replace("YYYY-MM-DDT00:00:00Z", $Timestamp)
    $Content = $Content.Replace("YYYY-MM-DD", $Today)
    return $Content
}

function Ensure-Directory {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        New-Item -ItemType Directory -Path $Path | Out-Null
    }
}

function Ensure-IndexEntry {
    param(
        [string]$IndexPath,
        [string]$FilePath,
        [string]$Type
    )

    $RelativePath = ($FilePath -replace "\\", "/")
    $Index = Get-Content -Raw -LiteralPath $IndexPath
    if ($Index -match [regex]::Escape("file: $RelativePath")) {
        return
    }

    $Entry = @"
  - file: $RelativePath
    type: $Type
    status: active
"@

    Set-Content -LiteralPath $IndexPath -Value ($Index.TrimEnd() + "`n" + $Entry) -Encoding UTF8
}

function Ensure-DocFromTemplate {
    param(
        [string]$TargetPath,
        [string]$TemplateName,
        [string]$Type
    )

    if (Test-Path -LiteralPath $TargetPath) {
        Write-Host "Skipped (exists): $TargetPath"
        return
    }

    $Content = Get-TemplateContent -TemplateName $TemplateName
    Set-Content -LiteralPath $TargetPath -Value $Content -Encoding UTF8
    Write-Host "Created: $TargetPath"

    if ($Type -and (Split-Path -Leaf $TargetPath) -ne "index.yaml") {
        Ensure-IndexEntry -IndexPath (Join-Path $DocsDir "index.yaml") -FilePath $TargetPath -Type $Type
    }
}

Ensure-Directory -Path $DocsDir

$IndexPath = Join-Path $DocsDir "index.yaml"
if (-not (Test-Path -LiteralPath $IndexPath)) {
    $IndexContent = Get-TemplateContent -TemplateName "index.yaml"
    Set-Content -LiteralPath $IndexPath -Value $IndexContent -Encoding UTF8
    Write-Host "Created: $IndexPath"
} else {
    Write-Host "Skipped (exists): $IndexPath"
}

Ensure-DocFromTemplate -TargetPath (Join-Path $DocsDir "plan.md") -TemplateName "plan.md" -Type "plan"
Ensure-DocFromTemplate -TargetPath (Join-Path $DocsDir "status.md") -TemplateName "status.md" -Type "status"
Ensure-DocFromTemplate -TargetPath (Join-Path $DocsDir "research.md") -TemplateName "research.md" -Type "research"

if ($IncludeRequirements) {
    Ensure-DocFromTemplate -TargetPath (Join-Path $DocsDir "requirements.md") -TemplateName "requirements.md" -Type "requirements"
}

if ($IncludeIssues) {
    Ensure-DocFromTemplate -TargetPath (Join-Path $DocsDir "issues.yaml") -TemplateName "issues.yaml" -Type "issues"
}

if ($IncludeLessons) {
    Ensure-DocFromTemplate -TargetPath (Join-Path $DocsDir "lessons.yaml") -TemplateName "lessons.yaml" -Type "lessons"
}

Write-Host ""
Write-Host "Project docs initialized for: $ProjectName"
Write-Host "Next: review docs/plan.md and docs/status.md, then fill in the goal, current phase, and next actions."
