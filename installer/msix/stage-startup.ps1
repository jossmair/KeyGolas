param([Parameter(Mandatory)][string]$PackageRoot)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath $PackageRoot).Path
$ManifestPath = Join-Path $Root 'AppxManifest.xml'
[xml]$Manifest = Get-Content -LiteralPath $ManifestPath -Raw
$Package = $Manifest.DocumentElement
$Desktop = 'http://schemas.microsoft.com/appx/manifest/desktop/windows10'
$Xmlns = 'http://www.w3.org/2000/xmlns/'
$Manager = [Xml.XmlNamespaceManager]::new($Manifest.NameTable)
$Manager.AddNamespace('f', $Package.NamespaceURI)
$Manager.AddNamespace('desktop', $Desktop)
$Apps = @($Manifest.SelectNodes('/f:Package/f:Applications/f:Application', $Manager) |
    Where-Object { [IO.Path]::GetFileName($_.GetAttribute('Executable')) -ieq 'KeyGolas.exe' })
if ($Apps.Count -ne 1) { throw 'Expected exactly one KeyGolas Application.' }
$Application = $Apps[0]
$Executable = $Application.GetAttribute('Executable')
if (-not (Test-Path -LiteralPath (Join-Path $Root $Executable) -PathType Leaf)) {
    throw 'KeyGolas.exe not found in the staged package.'
}
$Launcher = Join-Path (Split-Path (Join-Path $Root $Executable) -Parent) 'KeyGolasStartup.exe'
$LauncherInManifest = [IO.Path]::GetRelativePath($Root, $Launcher).Replace('/', '\')

$Compiler = Get-Command cl.exe -ErrorAction Stop
$Build = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $Build | Out-Null
try {
    $Source = Join-Path $PSScriptRoot 'StartupTask.cpp'
    $Output = Join-Path $Build 'KeyGolasStartup.exe'
    Push-Location $Build
    try {
        & $Compiler.Source /nologo /W4 /EHsc /std:c++20 /O2 /MT /DUNICODE /D_UNICODE $Source "/Fe:$Output" /link /SUBSYSTEM:WINDOWS WindowsApp.lib Shell32.lib
        if ($LASTEXITCODE -ne 0) { throw 'MSIX launcher build failed; run in x64 MSVC developer PowerShell.' }
    } finally { Pop-Location }

    $ExistingNamespace = $Package.GetNamespaceOfPrefix('desktop')
    if ($ExistingNamespace -and $ExistingNamespace -ne $Desktop) { throw 'Manifest desktop prefix collision.' }
    if (-not $ExistingNamespace) {
        $namespace = $Manifest.CreateAttribute('xmlns', 'desktop', $Xmlns)
        $namespace.Value = $Desktop
        $null = $Package.Attributes.Append($namespace)
    }
    $Ignored = @($Package.GetAttribute('IgnorableNamespaces') -split '\s+' | Where-Object { $_ })
    if ($Ignored -notcontains 'desktop') { $Package.SetAttribute('IgnorableNamespaces', (($Ignored + 'desktop') -join ' ')) }
    $Extensions = $Application.SelectSingleNode('f:Extensions', $Manager)
    if (-not $Extensions) {
        $Extensions = $Manifest.CreateElement('Extensions', $Package.NamespaceURI)
        $null = $Application.AppendChild($Extensions)
    }
    $Existing = @($Extensions.SelectNodes("desktop:Extension[@Category='windows.startupTask']", $Manager))
    if ($Existing.Count) { throw 'Existing StartupTask detected; start with a clean staged manifest.' }
    $Extension = $Manifest.CreateElement('desktop', 'Extension', $Desktop)
    $Extension.SetAttribute('Category', 'windows.startupTask')
    $Extension.SetAttribute('Executable', $LauncherInManifest)
    $Extension.SetAttribute('EntryPoint', 'Windows.FullTrustApplication')
    $Task = $Manifest.CreateElement('desktop', 'StartupTask', $Desktop)
    $Task.SetAttribute('TaskId', 'KeyGolasStartup')
    $Task.SetAttribute('Enabled', 'false')
    $Task.SetAttribute('DisplayName', 'KeyGolas')
    $null = $Extension.AppendChild($Task)
    $null = $Extensions.AppendChild($Extension)
    Copy-Item -LiteralPath $Output -Destination $Launcher -Force
    $Manifest.Save($ManifestPath)
} finally {
    $FullBuild = (Get-Item -LiteralPath $Build -Force).FullName
    $SafeTemp = (Get-Item -LiteralPath ([IO.Path]::GetTempPath()) -Force).FullName.TrimEnd('\')
    if ([IO.Path]::GetDirectoryName($FullBuild) -ine $SafeTemp -or
        [IO.Path]::GetFileName($FullBuild) -notmatch '^[0-9a-f-]{36}$' -or
        ((Get-Item -LiteralPath $FullBuild -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Unexpected temporary build directory; refusing cleanup.'
    }
    Remove-Item -LiteralPath $FullBuild -Recurse -Force
}
