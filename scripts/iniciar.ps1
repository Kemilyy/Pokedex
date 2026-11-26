param([switch]$Parar, [switch]$SomenteAPI)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
Push-Location $raiz
try {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        throw 'Instale e inicie o Docker Desktop antes de executar este script.'
    }
    docker info *> $null
    if ($LASTEXITCODE -ne 0) { throw 'Abra o Docker Desktop e aguarde o mecanismo iniciar.' }
    if ($Parar) {
        docker compose down
        if ($LASTEXITCODE -ne 0) { throw 'Não foi possível parar os serviços.' }
        Write-Host 'Serviços parados. Os dados do MongoDB foram preservados.'
        return
    }
    if ($SomenteAPI) {
        docker compose up --build -d mongo importar backend
    } else {
        docker compose up --build -d
    }
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao iniciar. Consulte: docker compose logs' }
    Write-Host 'Aguardando a API e a importação inicial...'
    $url = if ($SomenteAPI) { 'http://localhost:8081/api/pokemons' } else { 'http://localhost:5173/api/pokemons' }
    for ($tentativa = 0; $tentativa -lt 40; $tentativa++) {
        try {
            $resposta = Invoke-WebRequest -Uri $url -TimeoutSec 3 -UseBasicParsing
            if ($resposta.StatusCode -eq 200) {
                Write-Host 'API disponível em http://localhost:8081/api/pokemons'
                Write-Host 'Frontend: http://localhost:5173 (se estiver usando Vite, mantenha seu terminal aberto).'
                return
            }
        } catch { Start-Sleep -Seconds 2 }
    }
    throw 'A aplicação ainda não respondeu. Consulte: docker compose logs backend importar mongo'
} finally { Pop-Location }
