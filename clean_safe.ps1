# Script de Limpeza SEGURA - Sistema TEC BAG
# Remove apenas arquivos que NÃO afetam sistema em execução

Write-Host "Limpeza SEGURA - Sistema em execução" -ForegroundColor Green

# Apenas remove arquivos temporários do Windows que são seguros
Write-Host "Procurando apenas Thumbs.db e desktop.ini..." -ForegroundColor Yellow

Get-ChildItem -Path . -Recurse -Filter "Thumbs.db" -Force | ForEach-Object {
    Write-Host "Removendo: $($_.FullName)" -ForegroundColor Red
    Remove-Item -Path $_.FullName -Force -ErrorAction SilentlyContinue
}

Get-ChildItem -Path . -Recurse -Filter "desktop.ini" -Force | ForEach-Object {
    Write-Host "Removendo: $($_.FullName)" -ForegroundColor Red
    Remove-Item -Path $_.FullName -Force -ErrorAction SilentlyContinue
}

Write-Host "Limpeza segura concluída!" -ForegroundColor Green
Write-Host "NOTA: Para limpeza completa, pare o sistema primeiro." -ForegroundColor Yellow