$ErrorActionPreference = 'Stop'
$url = 'https://raw.githubusercontent.com/joaopauloaramuni/desenvolvimento-e-integracao-de-aplicacoes-web/main/ATIVIDADES/ATIVIDADE%2004%20-%20SQL%20vs%20NoSQL/Script_Pokedex.sql'
Invoke-WebRequest -Uri $url -OutFile (Join-Path $PSScriptRoot '../Script_Pokedex.sql')
