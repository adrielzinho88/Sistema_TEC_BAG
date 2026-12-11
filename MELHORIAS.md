# Melhorias e próximos passos a serem implementados
## 1. Introdução
Este documento apresenta as melhorias planejadas para o Sistema TEC.BAG, visando aprimorar suas funcionalidades, desempenho e usabilidade. As melhorias estão organizadas em categorias, cada uma com uma descrição detalhada e um cronograma estimado para implementação.


## 2. Melhorias Críticas

**2.1 Migração de banco com Alembic/Flask-Migrate**
Garantir o histórico rastreavel de alterações no banco de dados, facilitando futuras mudanças e manutenções.

**2.2 Testes automatizados**
A pasta 'tests/' existe mas está esparsa. cobrir pleo menos o sendpoints críticos de nao_conforme.py, 'producao.py e autenticação.

**2.3 HTTPS em produção**
O Waitres serve HTTP puro. Colocar um proxy reverso (Nginx ou Caddy) para servir HTTPS, garantindo segurança na comunicação. (PS: Somente se o sistema for exposto externamente, caso contrário pode ser opcional)

**2.4 Auditoria de alterações (Audit Trail)**
Não há registros de quem realizou alterações e ou exclusoes no sistema. Implementar um sistema de auditoria para rastrear mudanças críticas, especialmente em dados de produção e não conformidades.

**2.5 Verificação de request**
Verificar a utilização das request, se está em conformidade o uso correto de PUT e GET.

## 3. Melhorias de Usabilidade

**3.1 Exportação de PDF para não conformes**
Manter a exportação existente via openpyxl. Gerar PDF das NC's com assinatura digital para melhorar o fluxco da qualidade e facilitar a comunicação entre chão de fábrica e gestão.
(Opções: ReportLab, WeasyPrint ou wkhtmltopdf)

**3.2 Dasboard cross-módulos**
Criar um dashboard unificado que mostre indicadores-chave de desempenho (KPIs) relacionados à produção, qualidade e eficiência, permitindo uma visão geral rápida do status da fábrica.

**3.3 Notificações e alertas**
Implementar um sistema de notificações e alertas para informar os usuários sobre eventos críticos, como não conformidades, falhas de prodção, alertas de manuteção preventiva (tanto excecutante quanto para quem planejou) NCs abetas a "x" dias sem assinatura.

## 4. 