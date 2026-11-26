$ErrorActionPreference = 'Stop'
$url = 'https://raw.githubusercontent.com/joaopauloaramuni/desenvolvimento-e-integracao-de-aplicacoes-web/main/ATIVIDADES/ATIVIDADE%2004%20-%20SQL%20vs%20NoSQL/Script_Pokedex.sql'
$raiz = Split-Path -Parent $PSScriptRoot
$destino = Join-Path $raiz 'Script_Pokedex.sql'
$temporario = Join-Path $raiz ('Script_Pokedex.download.' + [guid]::NewGuid().ToString('N') + '.sql')
try {
    Invoke-WebRequest -Uri $url -OutFile $temporario
    $sql = Get-Content -LiteralPath $temporario -Raw -Encoding utf8
    foreach ($tabela in @('Pokemon', 'Types', 'Trainers', 'Rel_Pokemon_Type', 'Rel_Trainer_Pokemon')) {
        if ($sql -notmatch ('CREATE\s+TABLE\s+' + $tabela + '\s')) {
            throw 'O download não contém todas as tabelas esperadas. O SQL atual foi preservado.'
        }
    }
    Move-Item -LiteralPath $temporario -Destination $destino -Force
    Write-Host 'Script_Pokedex.sql atualizado a partir da fonte oficial.'
} finally {
    if (Test-Path -LiteralPath $temporario) { Remove-Item -LiteralPath $temporario }
}
