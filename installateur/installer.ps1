# Lance le moteur (moteur.cs). Utilise par Installer.bat et Desinstaller.bat.
param([switch]$Retirer, [string]$Jeu)
$ErrorActionPreference = 'Stop'
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$fr = (Test-Path (Join-Path $ici 'langue-fr'))
try {
    Add-Type -Path (Join-Path $ici 'moteur.cs') -ReferencedAssemblies 'System.IO.Compression', 'System.IO.Compression.FileSystem', 'System.Core'
    if (-not $Jeu) { foreach ($d in $ici, (Split-Path -Parent $ici)) { if ($d -and [Moteur]::EstJeu($d)) { $Jeu = $d; break } } }
    while (-not $Jeu -or -not [Moteur]::EstJeu($Jeu)) {
        if ($fr) { $q = 'Glisse ici le dossier du jeu (celui qui contient le dossier data), puis Entree' } else { $q = 'Drop the game folder here (the one that contains the data folder), then press Enter' }
        $Jeu = (Read-Host $q).Trim().Trim('"')
    }
    $Jeu = (Resolve-Path -LiteralPath $Jeu).ProviderPath
    if ($Retirer) { [void][Moteur]::Retirer($Jeu, $fr) } else { [Moteur]::Installer($Jeu, (Join-Path $ici 'traduction.dat'), $fr) }
    exit 0
} catch {
    $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
    Write-Host ''; Write-Host $e.Message -ForegroundColor Red; exit 1
}
