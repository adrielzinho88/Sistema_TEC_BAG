#!/bin/bash
echo "============================================================"
echo "INICIANDO SERVIDOR FLASK - SISTEMA TEC BAG"
echo "============================================================"
echo ""

# Parar processos Flask existentes
echo "Parando processos Python existentes..."
pkill -f "python main.py" 2>/dev/null
sleep 1

# Carregar variáveis do .env se existir
if [ -f ".env" ]; then
    echo "Carregando variáveis do arquivo .env..."
    export $(grep -v '^#' .env | xargs)
fi

# Verificar se DATABASE_URL está definida
if [ -z "$DATABASE_URL" ]; then
    echo "ERRO: DATABASE_URL não configurada."
    echo "Crie um arquivo .env com a linha:"
    echo "  DATABASE_URL=postgresql://usuario:senha@localhost:5432/TEC_BAG.PSQL"
    exit 1
fi

echo "DATABASE_URL configurada!"

# Ativar virtualenv
if [ -d ".venv" ]; then
    echo "Ativando ambiente virtual..."
    source .venv/bin/activate
elif [ -d "venv" ]; then
    echo "Ativando ambiente virtual..."
    source venv/bin/activate
else
    echo "AVISO: Nenhum ambiente virtual encontrado. Usando Python do sistema."
fi

echo ""
echo "Iniciando servidor Flask..."
echo ""

# Ir para o diretório do script
cd "$(dirname "$0")"

python main.py
