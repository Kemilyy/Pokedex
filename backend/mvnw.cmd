@echo off
where mvn >nul 2>nul || (echo Maven nao encontrado. Instale Maven e configure o PATH. & exit /b 1)
mvn %*
