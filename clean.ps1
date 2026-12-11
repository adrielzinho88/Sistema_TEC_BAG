# Script de Limpeza - Sistema TEC BAG
# Remove arquivos temporários e desnecessários

Write-Host "Iniciando limpeza de arquivos temporários..." -ForegroundColor Green

# Remover pastas __pycache__
Write-Host "Removendo pastas __pycache__..." -ForegroundColor Yellow
Get-ChildItem -Path . -Recurse -Directory -Name "__pycache__" | ForEach-Object {
    $path = Join-Path -Path (Get-Location) -ChildPath $_
    Write-Host "Removendo: $path" -ForegroundColor Red
    Remove-Item -Path $path -Recurse -Force -ErrorAction SilentlyContinue
}

# Remover arquivos .pyc
Write-Host "Removendo arquivos .pyc..." -ForegroundColor Yellow
Get-ChildItem -Path . -Recurse -Filter "*.pyc" | ForEach-Object {
    Write-Host "Removendo: $($_.FullName)" -ForegroundColor Red
    Remove-Item -Path $_.FullName -Force -ErrorAction SilentlyContinue
}

# Remover arquivos .pyo
Write-Host "Removendo arquivos .pyo..." -ForegroundColor Yellow
Get-ChildItem -Path . -Recurse -Filter "*.pyo" | ForEach-Object {
    Write-Host "Removendo: $($_.FullName)" -ForegroundColor Red
    Remove-Item -Path $_.FullName -Force -ErrorAction SilentlyContinue
}

# Remover arquivos temporários comuns
Write-Host "Removendo arquivos temporários..." -ForegroundColor Yellow
$tempExtensions = @("*.tmp", "*.temp", "*.log", "*.bak", "*~", "Thumbs.db", ".DS_Store", "desktop.ini")

foreach ($extension in $tempExtensions) {
    Get-ChildItem -Path . -Recurse -Filter $extension -Force | ForEach-Object {
        Write-Host "Removendo: $($_.FullName)" -ForegroundColor Red
        Remove-Item -Path $_.FullName -Force -ErrorAction SilentlyContinue
    }
}

# Remover pasta de build se existir
if (Test-Path "build") {
    Write-Host "Removendo pasta build..." -ForegroundColor Yellow
    Remove-Item -Path "build" -Recurse -Force -ErrorAction SilentlyContinue
}

# Remover pasta dist se existir
if (Test-Path "dist") {
    Write-Host "Removendo pasta dist..." -ForegroundColor Yellow
    Remove-Item -Path "dist" -Recurse -Force -ErrorAction SilentlyContinue
}

# Remover pastas .pytest_cache se existir
Get-ChildItem -Path . -Recurse -Directory -Name ".pytest_cache" | ForEach-Object {
    $path = Join-Path -Path (Get-Location) -ChildPath $_
    Write-Host "Removendo: $path" -ForegroundColor Red
    Remove-Item -Path $path -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "Limpeza concluída!" -ForegroundColor Green
Write-Host "Arquivos temporários e desnecessários foram removidos." -ForegroundColor Cyan