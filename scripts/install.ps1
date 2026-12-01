[CmdletBinding()]
param(
  [string]$Repo,
  [string]$Ref,
  [string]$Source,
  [ValidateSet('codex','claude','pi','workbuddy','shared')][string]$Agent = 'codex',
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
$lock = $null
$lockOwned = $false
try {
  if ($Source -and ($Repo -or $Ref)) { throw 'Use -Source or -Repo/-Ref, not both.' }
  if (-not $Source -and -not $Repo) { $Repo = $env:CODEBASE_LEARNING_REPO_URL }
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
  $manifest = Get-Content -LiteralPath (Join-Path $Source 'SKILL.md') -Raw -Encoding UTF8
  $versionMatch = [regex]::Match($manifest, '(?m)^  version: (\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\s*$')
  if (-not $versionMatch.Success -or $manifest -notmatch '(?m)^name: codebase-learning-analyzer\s*$') { throw 'Invalid Skill identity or version.' }
  $version = $versionMatch.Groups[1].Value
  $destExplicit = [bool]$Dest
  $folder = switch ($Agent) {
    'claude' { '.claude/skills' }
    'workbuddy' { '.workbuddy/skills' }
    default { '.agents/skills' }
  }
  if (-not $Dest) {
    $root = if ($Scope -eq 'User') { $HOME } else { (Get-Location).Path }
    $Dest = Join-Path $root $folder
  }
  $destProvider = $null
  $destDrive = $null
  $Dest = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Dest, [ref]$destProvider, [ref]$destDrive)
  if ($destProvider.Name -ne 'FileSystem') { throw '-Dest must be a filesystem path.' }
  $target = Join-Path $Dest 'codebase-learning-analyzer'
  $separator = [IO.Path]::DirectorySeparatorChar
  # Mirror install.sh: fall back to user scope when the source is the default
  # project target and no -Dest was supplied.
  if (-not $destExplicit -and $Scope -eq 'Project' -and $Source.TrimEnd($separator) -ieq $target.TrimEnd($separator)) {
    $Scope = 'User'
    $Dest = Join-Path $HOME $folder
    $target = Join-Path $Dest 'codebase-learning-analyzer'
    Write-Warning 'Source overlaps the project destination; using user scope. Pass -Dest to install into a specific project.'
  }
  if ($Source.TrimEnd($separator) -ieq $target.TrimEnd($separator) -or
      $Source.StartsWith($target + $separator, [StringComparison]::OrdinalIgnoreCase) -or
      $target.StartsWith($Source + $separator, [StringComparison]::OrdinalIgnoreCase)) { throw 'Source and destination must not overlap.' }
  $destItem = Get-Item -LiteralPath $Dest -Force -ErrorAction SilentlyContinue
  $targetItem = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
  if ($destItem -and ($destItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Refusing a linked destination directory.' }
  if ($targetItem -and ($targetItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Refusing to replace a linked Skill.' }

  [void][IO.Directory]::CreateDirectory($Dest)
  $lock = Join-Path $Dest '.codebase-install.lock'
  try {
    if ([IO.Path]::DirectorySeparatorChar -eq '\') {
      # Windows directory moves fail atomically if the destination already exists.
      $candidate = Join-Path $Dest ('.codebase-lock-candidate-' + [guid]::NewGuid().ToString('N'))
      [void][IO.Directory]::CreateDirectory($candidate)
      try {
        [IO.Directory]::Move($candidate, $lock)
        $lockOwned = $true
      } finally {
        if (-not $lockOwned) {
          try { [IO.Directory]::Delete($candidate) }
          catch { Write-Warning "Could not clear lock candidate: $candidate" -WarningAction Continue }
        }
      }
    } else {
      $mkdir = (Get-Command mkdir -CommandType Application).Source
      & $mkdir $lock
      if ($LASTEXITCODE -ne 0) { throw 'mkdir failed.' }
      $lockOwned = $true
    }
  } catch {
    throw "Could not acquire install lock at '$lock'. Another install may be active. Confirm it has stopped before removing an empty stale lock. $($_.Exception.Message)"
  }

  $targetItem = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
  if ($targetItem -and ($targetItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Refusing to replace a linked Skill.' }
  if ($targetItem -and -not $Force) { throw 'Skill already exists. Review local changes, then use -Force to upgrade.' }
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
  try {
    if ($stage -and (Test-Path -LiteralPath $stage)) { Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction Continue }
  } finally {
    if ($lockOwned) {
      try { [IO.Directory]::Delete($lock) }
      catch { Write-Warning "Could not release install lock: $lock" -WarningAction Continue }
    }
    if ($temp -and (Test-Path -LiteralPath $temp)) { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction Continue }
  }
}
