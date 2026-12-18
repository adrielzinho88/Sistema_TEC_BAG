# 🔧 CORRECAO DO ERRO 500

## Problema
Ao acessar a rota `/preventiva/modelos/novo`, o sistema retornava erro **500 - INTERNAL SERVER ERROR**.

## Causa
A função `criar_modelo()` em `app/routes/preventivas.py` não estava passando as variáveis `modelo` e `itens` para o template `preventiva_modelo_form.html`.

O template esperava estas variáveis mesmo em modo GET (quando estamos criando um modelo novo):
- `modelo=None` (pois é um novo modelo)
- `itens=[]` (pois não há itens ainda)

Sem essas variáveis, o template tentava acessar propriedades de `None` e quebrava.

## Solução
Modificado a função `criar_modelo()` em `app/routes/preventivas.py` (linha ~100):

**Antes:**
```python
tipos = TipoManutencao.query.filter_by(ativo=True).all()
return render_template('preventiva_modelo_form.html', tipos=tipos)
```

**Depois:**
```python
tipos = TipoManutencao.query.filter_by(ativo=True).all()
return render_template('preventiva_modelo_form.html', tipos=tipos, modelo=None, itens=[])
```

## Resultado
✅ Rota `/preventiva/modelos/novo` agora retorna **200 OK**

## Arquivo Modificado
- `app/routes/preventivas.py` (linha 100)

## Teste de Validacao
Todas as rotas de preventivas agora funcionam:
- ✅ `/preventiva/modelos`
- ✅ `/preventiva/modelos/novo`
- ✅ `/preventiva/execucoes`
- ✅ `/preventiva/execucoes/nova`
- ✅ `/preventiva/relatorio`

---

**Status:** ✅ **CORRIGIDO**
