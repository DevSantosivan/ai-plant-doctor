param(
  [Parameter(Mandatory)][ValidateSet(2, 3, 8, 9, 10, 11, 12, 13)][int]$Lesson,
  [Parameter(Mandatory)][string]$Project,
  [switch]$WithSamples
)
$ErrorActionPreference = 'Stop'
$stages = @{
  2 = '02-setup'
  3 = 'training'
  8 = '08-first-page'
  9 = '09-camera'
  10 = '10-inference'
  11 = '11-interface'
  12 = '12-records'
  13 = '13-offline'
}
$projectPath = [IO.Path]::GetFullPath($Project)
if ($projectPath -eq $PSScriptRoot) { throw 'Choose a separate project folder.' }
if ($Lesson -eq 2) {
  if ((Test-Path -LiteralPath $projectPath) -and (Get-ChildItem -LiteralPath $projectPath -Force)) {
    throw 'Lesson 2 needs a new, empty project folder.'
  }
} elseif (-not (Test-Path -LiteralPath (Join-Path $projectPath 'package.json'))) {
  throw 'Complete Lesson 2 in the same project folder first.'
}

function Install-Tree([string]$Source, [string]$Destination) {
  [IO.Directory]::CreateDirectory($Destination) | Out-Null
  foreach ($file in Get-ChildItem -LiteralPath $Source -File -Recurse -Force) {
    $relative = $file.FullName.Substring($Source.Length).TrimStart([char]92, [char]47)
    $target = Join-Path $Destination $relative
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target)) | Out-Null
    Copy-Item -LiteralPath $file.FullName -Destination $target -Force
    Write-Output $relative
  }
}

$source = Join-Path $PSScriptRoot $stages[$Lesson]
if ($Lesson -eq 3) {
  Install-Tree $source (Join-Path $projectPath 'training')
  if ($WithSamples) {
    Install-Tree (Join-Path $PSScriptRoot 'SAMPLE-DATA') (Join-Path $projectPath 'classroom-photos')
  }
} else {
  Install-Tree $source $projectPath
}
if ($Lesson -eq 2) {
  [IO.Directory]::CreateDirectory((Join-Path $projectPath 'public')) | Out-Null
  [IO.Directory]::CreateDirectory((Join-Path $projectPath 'src')) | Out-Null
}
