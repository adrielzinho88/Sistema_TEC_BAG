# Reorganização do Menu - Tecelagem Bag

## Data da Modificação
23 de abril de 2026

## Objetivo
Reorganizar as páginas do sistema criando uma subdivisão "TECELAGEM BAG" dentro da seção POLIJUTA, agrupando todos os módulos relacionados à Tecelagem Bag.

## Estrutura Anterior

```
# POLIJUTA
  ├─ Produção Tecelagem Bag
  │  ├─ Leituras do Contador
  │  ├─ Metas
  │  └─ Lançamento de Aparas
  ├─ Recursos Tecelagem Bag
  │  ├─ Maquinas
  │  ├─ Produtos
  │  ├─ Tipos de Tecido
  │  └─ Funcionários
  ├─ Relatórios Tecelagem Bag
  │  ├─ Dashboard
  │  ├─ Premiações
  │  ├─ Histórico
  │  └─ Exportar
  ├─ Qualidade
  ├─ Manutenção
  └─ Acabamento
```

## Nova Estrutura Implementada

```
# POLIJUTA
  ├─ ▼ TECELAGEM BAG                      ← NOVA SUBDIVISÃO
  │  │
  │  ├─ Produção Tecelagem Bag
  │  │  ├─ Leituras do Contador
  │  │  ├─ Metas
  │  │  └─ Lançamento de Aparas
  │  │
  │  ├─ Recursos Tecelagem Bag
  │  │  ├─ Maquinas
  │  │  ├─ Produtos
  │  │  ├─ Tipos de Tecido
  │  │  └─ Funcionários
  │  │
  │  └─ Relatórios Tecelagem Bag
  │     ├─ Dashboard
  │     ├─ Premiações
  │     ├─ Histórico
  │     └─ Exportar
  │
  ├─ Qualidade
  │  ├─ Liberação de Produto
  │  └─ Ata de Qualidade
  │
  ├─ Manutenção
  │  ├─ Paradas de Máquinas
  │  ├─ Manutenção
  │  └─ MTBF & MTTR
  │
  ├─ Acabamento
  │  └─ (páginas de acabamento...)
  │
  └─ Extrusão
     └─ (páginas de extrusão...)
```

## Modificações Realizadas

### 1. Arquivo: `app/__init__.py`
- Atualizado o dicionário `access_sections` na função `users_page()`
- Criada estrutura hierárquica com `is_parent: True` e `subgroups`
- Agrupados os três módulos de Tecelagem Bag sob uma seção pai

### 2. Arquivo: `app/templates/base.html`
- Seção POLIJUTA reorganizada com nova hierarquia visual
- Adicionado elemento `nav-section-parent` para "TECELAGEM BAG"
- Aplicado indentação visual (padding-left) para diferenciar níveis:
  - Nível 1: TECELAGEM BAG (nav-section-parent)
  - Nível 2: Produção/Recursos/Relatórios (nav-subtitle com 20px padding)
  - Nível 3: Links das páginas (30px padding)

### 3. Arquivo: `app/static/css/styles.css`
- Criado novo estilo `.nav-section-parent`:
  ```css
  .nav-item.nav-section-parent {
      padding: 8px 1.5rem;
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: rgba(255, 255, 255, 0.7);
      opacity: 1;
      background-color: rgba(255, 255, 255, 0.05);
      margin: 8px 0 4px 0;
      border-left: 3px solid rgba(74, 144, 226, 0.6);
  }
  ```

## Aplicação em Outras Seções

A mesma estrutura foi aplicada na seção **SUPRA** para manter consistência visual em todo o sistema.

## Benefícios da Reorganização

1. **Organização Visual Melhorada**: Hierarquia clara dos módulos
2. **Agrupamento Lógico**: Todas as funcionalidades de Tecelagem Bag estão agrupadas
3. **Navegação Intuitiva**: Fácil identificação das seções e sub-seções
4. **Escalabilidade**: Estrutura preparada para adicionar mais subdivisões no futuro
5. **Consistência**: Mesma abordagem aplicada em múltiplas seções (POLIJUTA e SUPRA)

## Observações Técnicas

- A permissão de acesso (`has_page_access`) continua funcionando individualmente por página
- A seção pai (TECELAGEM BAG) é exibida apenas se o usuário tiver acesso a pelo menos uma página dentro dela
- O ícone "▼" indica visualmente que é uma seção expansível/agrupadora
- A barra lateral azul (border-left) destaca visualmente as seções pai

## Testes Recomendados

1. ✅ Verificar navegação em todos os perfis de usuário
2. ✅ Confirmar que as permissões de acesso estão funcionando corretamente
3. ✅ Validar o visual em diferentes resoluções de tela
4. ✅ Testar comportamento do menu colapsável (se aplicável)
