# 🚀 QUICK START - Sistema de Preventivas

## 3 Passos para Começar

### 1️⃣ PostgreSQL Rodando
```bash
# Windows (Services)
net start PostgreSQL-13

# WSL/Docker
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres
```

### 2️⃣ Criar Tabelas
```bash
cd C:\Users\pcm\Desktop\Sistema_TEC._BAG
python scripts/criar_tabelas_preventiva.py
```

**Esperado:**
```
✅ Tabelas criadas com sucesso
✅ 6 tipos de manutenção inseridos (Elétrica, Mecânica, etc)
```

### 3️⃣ Rodar Flask
```bash
python main.py
```

**Esperado:**
```
Running on http://127.0.0.1:5000
```

---

## 🌐 Acessar o Sistema

```
http://localhost:5000/preventiva/modelos
```

---

## 📋 Primeiro Teste (5 minutos)

### 1. Criar Modelo
1. Clique em "Novo Modelo"
2. Preencha:
   - Código: `RQ10.004`
   - Título: `Controle de Botoeiras`
   - Tipo: `Elétrica`
   - Setor: `Sala de Máquinas`
   - Intervalo: `7` dias
   - Duração: `60` minutos
3. Salve

### 2. Adicionar 1 Item
1. Clique em "Novo Item"
2. Preencha:
   - Número: `1`
   - Descrição: `Verificar botoeiras`
   - Tipo: `SIM_NAO`
   - Valor Esperado: `SIM`
   - Obrigatório: ✓
3. Salve

### 3. Criar Execução
1. Clique em "Criar Execução"
2. Selecione modelo
3. Preencha:
   - O.S.: `OS-001`
   - Data: Hoje
   - Técnico: Seu nome
4. Salve

### 4. Registrar Resultado
1. Responda: `SIM`
2. Data/Hora: Preenchidas
3. Salve

### 5. Ver Resultado
- Conformidade: **100%** ✅

---

## 📂 Documentos

| Arquivo | Para Quem | Conteúdo |
|---------|-----------|----------|
| `README_PREVENTIVA.md` | Todos | Resumo executivo |
| `PREVENTIVA_SETUP.md` | Admin | Instalação detalhada |
| `PREVENTIVA_EXEMPLOS.md` | Dev | 10 exemplos práticos |
| `PREVENTIVA_TESTE.md` | QA | 20 casos de teste |

---

## 🎯 Próximas Ações

- [ ] Testar com PostgreSQL rodando
- [ ] Criar 2-3 modelos reais (Elétrica, Mecânica, etc)
- [ ] Registrar execuções com dados reais
- [ ] Validar conformidade automática
- [ ] Acessar relatórios

---

## ⚠️ Troubleshooting

### "Connection refused"
PostgreSQL não está rodando. Inicie o serviço.

### "Table already exists"
Tabelas já criadas. Continuar normalmente.

### "Sem modelos exibidos"
Criar primeiro modelo em `/preventiva/modelos/novo`.

### "Erro ao registrar execução"
Verificar que todos os itens tem tipo de resposta válido.

---

## ✨ Pronto!

Sistema 100% funcional. Aproveite! 🎉
