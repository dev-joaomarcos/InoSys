# Pendências

Atualizado em 16/11/2026. Ao resolver um item, remova-o daqui e atualize o documento do assunto. Decisões já tomadas ficam em [arquitetura.md](arquitetura.md#decisões-de-projeto).

## Antes da demo

| Tema | Situação |
| --- | --- |
| Deploy real | Repositório preparado e verificado localmente. Falta executar no Railway ([deploy-railway.md](deploy-railway.md)) |
| Ensaio da demo | O [roteiro](roteiro-demo.md) existe, mas ainda não foi ensaiado no ambiente publicado |
| Dependência de CDN | Bootstrap, HTMX, ícones e fontes vêm da internet. Se a rede do local da demo bloquear CDN, as telas ficam sem estilo e sem os ícones de alerta e badge. Testar no local ou ter o celular como roteador |
| Avisar o autor do design system | O HTML foi renomeado para `INOSYS-DESIGN-SYSTEM.html` e passou para a versão 2.1. Ele precisa partir desta versão nas próximas edições |

## Depois da demo

### Funcionalidade

| Tema | O que fazer |
| --- | --- |
| Log de ações | Registrar qual registro foi alterado, além de quem, ação e quando |
| Anonimização de entregadores | Avaliar estender o RF15 a entregadores (nome e contato são dados pessoais) |
| Gráficos | Decidir entre manter HTML/CSS ou adotar biblioteca |
| Backup diário do banco (RNF10) | Nada configurado. Depende do plano do Railway |
| Telas de erro | Hoje só existe `403.html`. Com `DEBUG=False`, os outros erros mostram a página crua do Django: "Not Found" no 404 e "Server Error (500)" no 500, que foi o que apareceu quando as migrações não tinham rodado no primeiro deploy. Criar `404.html` e `500.html` no visual do sistema, com texto em português e um caminho de volta (início ou login). Cuidado no 500: ele é exibido quando algo já quebrou, possivelmente o próprio banco, então o template não pode consultar o banco nem depender do usuário logado. Avaliar também a mensagem de erro dentro de modais HTMX, onde hoje uma falha do servidor não mostra nada |

### Design system

| Tema | O que fazer |
| --- | --- |
| Tema escuro | Previsto no design system, não implementado. Exige tokens escuros, revisão das cores soltas restantes no CSS e teste das 11 telas |
| Badge escuro | No documento é navy sólido com texto branco; no sistema, navy translúcido com texto navy. Escolher um |
| Visual da tela de login | A moldura de 920px fica centralizada com muito espaço vazio em volta, principalmente em telas grandes. Avaliar um layout de tela cheia: painel navy ocupando um lado inteiro da janela e o formulário no outro. Manter o empilhamento abaixo de 820px e atualizar a seção "Tela de login" do design system |
| Navegação pelo logo | Relato de uso: clicar no logo do InoSys levou à landing page, e de lá o botão "Entrar" leva de volta ao login, num vaivém. No código, o logo da sidebar aponta para `/`, que para quem está logado mostra a seleção de módulos, não a landing. Já o logo da tela de login aponta para `/sobre/` (a landing). Reproduzir para achar o caso exato: logo do login, sessão expirada (60 minutos sem uso ou navegador fechado faz `/` mostrar a landing), ou outro. Definir para onde cada logo deve levar em cada situação |

### Código e repositório

| Tema | Situação | O que fazer |
| --- | --- | --- |
| `docs/arquivo/mockups-front/` | Arquivamento temporário dos mockups | Remover |
| Integração contínua | Os 109 testes só rodam se alguém lembrar | Workflow simples do GitHub Actions |
| Capturas da landing page | Imagens estáticas com data fixa; ficam defasadas se as telas mudarem | Refazer após mudança visual ([frontend.md](frontend.md#capturas-de-tela)) |
| CDN sem verificação de integridade | As tags de Bootstrap, ícones e HTMX não têm `integrity` | Acrescentar SRI ou servir os arquivos localmente |
| Healthcheck no Railway | Não configurado; exige ajuste no `settings.py` | Ver [deploy-railway.md](deploy-railway.md) |
| Configuração do Railway em código (IaC) | Os comandos de build, pré-deploy e start ficam só no painel. O formato novo do Railway, que substitui o `railway.json`, é um arquivo TypeScript (`.railway/railway.ts`, com o pacote `railway` do npm; há versão Python em beta) aplicado à mão com `railway config plan` e `railway config apply`. Atenção: com um arquivo único, o que não estiver declarado é apagado no `apply`, inclusive o banco | Gerar o arquivo a partir do projeto real com `railway config pull`, revisar o `plan` antes de qualquer `apply` e combinar quem aplica as mudanças |
