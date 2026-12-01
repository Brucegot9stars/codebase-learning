[CmdletBinding()]
param(
  [string]$Repo = $env:CODEBASE_LEARNING_REPO_URL,
  [string]$Ref,
  [string]$Source,
  [ValidateSet('codex','claude','shared')][string]$Agent = 'codex',
  [ValidateSet('Project','User')][string]$Scope = 'Project',
  [string]$Dest,
  [switch]$Force
)
# Dest is the parent skills directory, not the final Skill directory.
$ErrorActionPreference = 'Stop'
$localSource = Join-Path $PSScriptRoot '..\.agents\skills\codebase-learning-analyzer'
$temp = $null
$stage = $null
$backup = $null
try {
  if ($Source -and ($Repo -or $Ref)) { throw 'Use -Source or -Repo/-Ref, not both.' }
  if ($Repo) {
    if (-not $Ref) { throw 'Remote installation requires an explicit -Ref (tag, branch or commit).' }
    if ($Ref.StartsWith('-') -or $Repo.StartsWith('-')) { throw 'Invalid repository or ref.' }
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git is required.' }
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('codebase-learning-' + [guid]::NewGuid().ToString('N'))
    # git clone --branch does not accept a commit SHA; fetch by ref does.
    & git init -q $temp
    if ($LASTEXITCODE -ne 0) { throw 'Git init failed; destination unchanged.' }
    & git -C $temp remote add origin -- $Repo
    if ($LASTEXITCODE -ne 0) { throw 'Git remote add failed; destination unchanged.' }
    & git -C $temp fetch -q --depth 1 origin $Ref
    if ($LASTEXITCODE -ne 0) { throw "Git fetch failed for ref: $Ref; destination unchanged." }
    & git -C $temp checkout -q FETCH_HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Git checkout failed; destination unchanged.' }
    $Source = Join-Path $temp '.agents\skills\codebase-learning-analyzer'
  } elseif ($Ref) {
    throw '-Ref requires -Repo; local installs use the current checkout.'
  } elseif (-not $Source) {
    $Source = $localSource
  }
  $Source = (Resolve-Path -LiteralPath $Source).Path
  $directSkill = Join-Path $Source 'SKILL.md'
  $nestedSkill = Join-Path $Source '.agents\skills\codebase-learning-analyzer\SKILL.md'
  if (-not (Test-Path -LiteralPath $directSkill) -and (Test-Path -LiteralPath $nestedSkill)) {
    $Source = Join-Path $Source '.agents\skills\codebase-learning-analyzer'
  }
  foreach ($file in @('SKILL.md','references/report-template.md','references/seven-round-review.md','agents/openai.yaml')) {
    if (-not (Test-Path -LiteralPath (Join-Path $Source $file) -PathType Leaf)) { throw "Missing source file: $file" }
  }
  $manifest = Get-Content -LiteralPath (Join-Path $Source 'SKILL.md') -Raw
  $versionMatch = [regex]::Match($manifest, '(?m)^  version: (\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\s*$')
  if (-not $versionMatch.Success -or $manifest -notmatch '(?m)^name: codebase-learning-analyzer\s*$') { throw 'Invalid Skill identity or version.' }
  $version = $versionMatch.Groups[1].Value
  $destExplicit = [bool]$Dest
  if (-not $Dest) {
    $folder = if ($Agent -eq 'claude') { '.claude/skills' } else { '.agents/skills' }
    $root = if ($Scope -eq 'User') { $HOME } else { (Get-Location).Path }
    $Dest = Join-Path $root $folder
  }
  $Dest = [IO.Path]::GetFullPath($Dest)
  $target = Join-Path $Dest 'codebase-learning-analyzer'
  $separator = [IO.Path]::DirectorySeparatorChar
  # Mirror install.sh: fall back to user scope when the source is the default
  # project target and no -Dest was supplied.
  if (-not $destExplicit -and $Scope -eq 'Project' -and $Source.TrimEnd($separator) -ieq $target.TrimEnd($separator)) {
    $folder = if ($Agent -eq 'claude') { '.claude/skills' } else { '.agents/skills' }
    $Dest = Join-Path $HOME $folder
    $target = Join-Path $Dest 'codebase-learning-analyzer'
    Write-Warning 'Source overlaps the project destination; using user scope. Pass -Dest to install into a specific project.'
  }
  if ($Source.TrimEnd($separator) -ieq $target.TrimEnd($separator) -or
      $Source.StartsWith($target + $separator, [StringComparison]::OrdinalIgnoreCase) -or
      $target.StartsWith($Source + $separator, [StringComparison]::OrdinalIgnoreCase)) { throw 'Source and destination must not overlap.' }
  if ((Test-Path -LiteralPath $target) -and -not $Force) { throw 'Skill already exists. Review local changes, then use -Force to upgrade.' }
  New-Item -ItemType Directory -Force -Path $Dest | Out-Null
  if ((Get-Item -LiteralPath $Dest).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Refusing a linked destination directory.' }
  if ((Test-Path -LiteralPath $target) -and ((Get-Item -LiteralPath $target -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Refusing to replace a linked Skill.' }
  $stage = Join-Path $Dest ('.codebase-stage-' + [guid]::NewGuid().ToString('N'))
  Copy-Item -LiteralPath $Source -Destination $stage -Recurse
  if (Test-Path -LiteralPath $target) {
    $backup = Join-Path $Dest ('.codebase-backup-' + [guid]::NewGuid().ToString('N'))
    Move-Item -LiteralPath $target -Destination $backup
  }
  try { Move-Item -LiteralPath $stage -Destination $target; $stage = $null }
  catch {
    if ($backup) { Move-Item -LiteralPath $backup -Destination $target; $backup = $null }
    throw
  }
  if ($backup) { Write-Output "Previous installation preserved at: $backup" }
  Write-Output "Installed codebase-learning-analyzer v$version"
  Write-Output "Agent: $Agent | Scope: $Scope | Location: $target"
  Write-Output 'Restart the Agent or start a new session. Multi-agent review requires host support.'
} finally {
  if ($stage -and (Test-Path -LiteralPath $stage)) { Remove-Item -LiteralPath $stage -Recurse -Force }
  if ($temp -and (Test-Path -LiteralPath $temp)) { Remove-Item -LiteralPath $temp -Recurse -Force }
}
