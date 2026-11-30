# Deploy no Railway

Estado em 25/11/2026: o sistema está publicado no Railway.

> **Os comandos de build, pré-deploy e start ficam no painel do Railway, não no repositório.** O projeto tinha um `railway.json` com esses comandos, mas o Railway descontinuou esse formato e serviços novos não o leem. No primeiro deploy o pré-deploy não rodou por isso, e as migrações foram aplicadas à mão pelo console. O arquivo foi removido. O formato que substitui o `railway.json` (Infrastructure as Code) fica para depois da demo; ver [pendências](pendencias.md).

## O que o repositório já traz

| Item | Onde |
| --- | --- |
| Versão do Python | `.python-version` (3.14). Sem ele o builder usaria a versão padrão dele, mais antiga |
| Comandos de build, pré-deploy e start | Painel do serviço (Settings). Não estão no repositório |
| Configuração por variáveis de ambiente | `inosys/settings.py` com django-environ |
| PostgreSQL por `DATABASE_URL` | `settings.py`; driver psycopg 3 |
| Servidor de aplicação | gunicorn |
| Arquivos estáticos | WhiteNoise; `STATIC_ROOT = staticfiles/`; storage com manifesto e compressão |
| HTTPS atrás de proxy | `SECURE_PROXY_SSL_HEADER`; redirecionamento, cookies seguros e HSTS quando `DEBUG=False` |
| Preparação do banco a cada deploy | comando `preparar_deploy`: `migrate`, `clearsessions` e `criar_admin` |
| Administrador inicial | comando `criar_admin`, chamado pelo `preparar_deploy` |
| Dados de demonstração | comando `popular_demo`, rodado à mão |

### Comandos no painel

No painel do Railway, abra o serviço do Django e preencha em **Settings**:

| Campo | Valor |
| --- | --- |
| Build Command | `python manage.py collectstatic --noinput` |
| Pre-Deploy Command | `python manage.py preparar_deploy` |
| Start Command | `gunicorn inosys.wsgi:application --bind 0.0.0.0:$PORT` |

Cada campo tem **um comando só**, sem `&&`. É por isso que existe o `preparar_deploy`: ele roda as três etapas de preparação do banco em sequência, dentro do próprio Django.

Esses valores existem só no painel. Se alguém criar outro serviço ou outro projeto no Railway, precisa preenchê-los de novo a partir desta tabela.

### O que acontece em cada deploy

| Etapa | O que faz |
| --- | --- |
| Build | Instala o `requirements.txt` e roda o `collectstatic` |
| Pré-deploy (`preparar_deploy`) | 1. `migrate`: aplica as migrações pendentes. 2. `clearsessions`: apaga as sessões vencidas. 3. `criar_admin`: cria o administrador inicial, se ainda não existir |
| Start | Sobe o gunicorn |

Cada etapa do `preparar_deploy` só faz o que falta, então ele pode rodar em todo deploy. Se uma etapa falhar, o comando termina com erro e, segundo a documentação do Railway, a versão nova não segue para o ar. Um deploy não desloga quem está usando o sistema.

No log do deploy, o pré-deploy aparece assim quando deu certo:

```text
preparar_deploy: Migrações (migrate)
preparar_deploy: Sessões vencidas (clearsessions)
preparar_deploy: Administrador inicial (criar_admin)
preparar_deploy: concluído.
```

Se essas linhas não aparecerem, o pré-deploy não rodou. Confira o campo no painel e use o console (abaixo) para rodar `python manage.py preparar_deploy` à mão.

## Console do servidor

Para rodar comandos do Django em produção (dados da demo, trocar senha, conferir migrações):

1. No painel, abra o serviço do Django e a aba **Console**. Se ela não aparecer, ative o recurso "In-browser shell" em <https://railway.com/account/feature-flags>. Alternativa pelo terminal da sua máquina: instalar o CLI (`npm i -g @railway/cli`), depois `railway login`, `railway link` e `railway ssh`.
2. O terminal do console não encontra o Python sozinho. Rode estas duas linhas toda vez que abrir o console:

   ```bash
   export PATH=/app/.venv/bin:/mise/shims:$PATH
   cd /app
   ```

3. Depois disso, os comandos funcionam normalmente:

| Para | Comando |
| --- | --- |
| Conferir a configuração de produção | `python manage.py check --deploy` |
| Ver quais migrações foram aplicadas (`[X]`) | `python manage.py showmigrations` |
| Preparar o banco à mão | `python manage.py preparar_deploy` |
| Carregar os dados da demo | `python manage.py popular_demo --senha "..."` |
| Trocar a senha de um usuário | `python manage.py changepassword <usuario>` |
| Apagar todos os dados (irreversível) | `python manage.py flush`; ver "Recomeçar os dados da demo" |

O `check --deploy` mostra dois avisos esperados, `W005` e `W021`, sobre opções extras do HSTS. Eles não se aplicam a um endereço `*.up.railway.app`.

Não use `railway run`: ele roda o comando **na sua máquina** com as variáveis do Railway, e o endereço interno do banco não é acessível de fora.

## Arquivos estáticos

Não há pasta para criar. Cada app guarda seus arquivos em `<app>/static/<app>/`. No build, `collectstatic` copia tudo para `staticfiles/`, gera nomes com hash (`estilos.653f0ded835d.css`) e versões comprimidas. O WhiteNoise serve essa pasta pelo próprio gunicorn.

Duas consequências:

1. **`collectstatic` é obrigatório.** Com o storage de manifesto, se ele não rodar, toda página responde erro 500.
2. **`collectstatic` precisa da `SECRET_KEY` no build**, porque o `settings.py` não tem valor padrão para ela. Defina a variável antes do primeiro build.

O sistema não tem upload de arquivos: não há `MEDIA_ROOT` nem volume para configurar.

Os mockups em `docs/arquivo/mockups-front/` não participam do deploy.

## Passo a passo

1. **Criar o projeto** no Railway e conectar o repositório do GitHub, escolhendo a branch da demo.
2. **Adicionar um PostgreSQL** ao projeto.
3. **Definir as variáveis** no serviço web, antes do primeiro build:

   | Variável | Valor |
   | --- | --- |
   | `SECRET_KEY` | Chave longa e aleatória, exclusiva da produção |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | Domínio público sem `https://` (ex.: `inosys.up.railway.app`) |
   | `CSRF_TRUSTED_ORIGINS` | Origem completa (ex.: `https://inosys.up.railway.app`) |
   | `DATABASE_URL` | Referência à variável do serviço Postgres (ex.: `${{Postgres.DATABASE_URL}}`) |
   | `ADMIN_USUARIO` | Nome de acesso do Administrador inicial (ex.: `admin`) |
   | `ADMIN_SENHA` | Senha do primeiro acesso. Será trocada obrigatoriamente no primeiro login |
   | `ADMIN_NOME` | Opcional. Nome de exibição; o padrão é "Administrador" |
   | `SESSAO_MINUTOS` | Opcional. Minutos sem uso até a sessão expirar; o padrão é 60 |

   Para gerar a chave: `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`.

4. **Gerar o domínio público** do serviço (Settings → Networking) e conferir `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` com ele.
5. **Preencher os comandos no painel** (seção "Comandos no painel").
6. **Fazer o deploy** e conferir no log as linhas do `preparar_deploy`.
7. **Entrar com o Administrador** e trocar a senha.
8. **Carregar os dados de demonstração** (seção abaixo).
9. **Conferir** com a lista de verificação.

Depois do primeiro acesso, `ADMIN_SENHA` pode ser removida das variáveis. O `criar_admin` não recria nem altera um usuário que já existe.

## Administrador inicial: `criar_admin`

- Lê `ADMIN_USUARIO` e `ADMIN_SENHA` do ambiente.
- Cria o usuário com perfil Administrador e senha temporária, só se ele ainda não existir.
- Sem as variáveis, ou com o usuário já criado, não faz nada e termina com sucesso. Por isso pode ficar no pré-deploy para sempre.
- Um administrador criado por `createsuperuser` não vem marcado com senha temporária, então a troca no primeiro acesso não é exigida.

## Dados de demonstração: `popular_demo`

Cria três usuários (`paula`, `fabio`, `gustavo`), 9 materiais, 25 movimentações, 4 entregadores e 20 entregas, com datas relativas ao dia em que roda. Os dados são fixos e batem com o [roteiro da demo](roteiro-demo.md).

- Só roda em banco sem materiais nem entregadores.
- A senha dos três usuários vem de `--senha` ou da variável `DEMO_SENHA`. Ela não fica no código.
- Com `--se-vazio`, sai sem erro quando o banco já tem dados ou a senha não foi definida.

Duas formas de rodar em produção:

| Forma | Como |
| --- | --- |
| Console do servidor (recomendado) | Ver "Console do servidor" acima |
| Variável `DEMO_SENHA` + console | Definir `DEMO_SENHA` no Railway e rodar `python manage.py popular_demo --se-vazio` no console. Depois, apagar a variável |

Rode o comando no dia da demo ou na véspera: como as datas são relativas, dados carregados há semanas saem da janela de 30 dias da visão geral.

### Recomeçar os dados da demo

O `popular_demo` só roda em banco sem materiais nem entregadores. Se o banco já tiver dados de testes, dá para limpá-lo sem recriar o serviço PostgreSQL: o `flush` do Django apaga todos os registros e mantém as tabelas, então as migrações continuam aplicadas.

**É irreversível.** O `flush` apaga tudo: usuários (inclusive o administrador), materiais, movimentações, entregadores, entregas, log de ações e sessões. Todo mundo é deslogado.

1. **Antes de começar**, confira nas variáveis do serviço do Django se `ADMIN_USUARIO` e `ADMIN_SENHA` existem. Se a `ADMIN_SENHA` foi apagada depois do primeiro acesso, defina-a de novo: sem ela, o administrador não é recriado.
2. No console do servidor (com o `export PATH` da seção "Console do servidor"):

   ```bash
   python manage.py flush              # pede para digitar "yes"
   python manage.py criar_admin
   python manage.py popular_demo --senha "a-senha-dos-usuarios"
   ```

3. Entre com o administrador (a troca de senha volta a ser exigida) e confira a Visão Geral: 3 materiais abaixo do mínimo, 5 entregas em aberto e 4 divergências.

Sem as variáveis do administrador, use `python manage.py createsuperuser` no lugar do `criar_admin`. Ele pergunta usuário e senha na hora, mas não exige troca no primeiro acesso.

O `flush` não altera o código, as migrações nem as variáveis do Railway. O sistema em si continua sem exclusão de registros; o `flush` é uma ferramenta de manutenção, só para o console.

## Conferência depois do deploy

- [ ] `/login/` abre com estilo e logo (prova que os estáticos estão sendo servidos)
- [ ] Login do admin funciona e exige troca de senha
- [ ] Salvar um material funciona (prova que CSRF e HTMX estão certos)
- [ ] Um usuário de cada perfil vê só os módulos dele
- [ ] `/visao-geral/` mostra dados
- [ ] `http://` redireciona para `https://`

## Problemas prováveis

| Sintoma | Causa provável |
| --- | --- |
| Build falha em `collectstatic` com erro de `SECRET_KEY` | Variável não definida antes do build |
| Build usa Python diferente de 3.14 | `.python-version` ausente na branch publicada |
| Erro 500 em todas as telas, "Missing staticfiles manifest entry" | `collectstatic` não rodou |
| Erro 400 "Bad Request" | Domínio fora de `ALLOWED_HOSTS` |
| Erro 403 ao salvar qualquer formulário | `CSRF_TRUSTED_ORIGINS` sem o domínio, ou sem `https://` |
| Redirecionamento infinito | Proxy não está enviando `X-Forwarded-Proto` |
| Ninguém consegue entrar | O pré-deploy não rodou ou faltam `ADMIN_USUARIO`/`ADMIN_SENHA`. Ver o log; no console, `python manage.py preparar_deploy` |
| Erro 500 com "no such table" ou "relation does not exist" | Migrações não aplicadas. No console, `python manage.py preparar_deploy` |
| `python: command not found` no console | Falta o `export PATH=...` da seção "Console do servidor" |
| Telas sem estilo, mas funcionando | CDN bloqueado na rede de quem acessa (Bootstrap, HTMX e fontes vêm de CDN) |
| Healthcheck falha e o deploy não sobe | Ver abaixo |

## Healthcheck

Não está configurado, de propósito. Com o `settings.py` atual ele falharia por dois motivos:

- a requisição chega com o host `healthcheck.railway.app`, que precisaria estar em `ALLOWED_HOSTS`;
- ela chega em HTTP, e `SECURE_SSL_REDIRECT` responde com redirecionamento em vez de 200.

Para ativar no futuro: criar uma rota simples (por exemplo `/saude/`), incluí-la em `SECURE_REDIRECT_EXEMPT`, liberar o host e configurar o caminho do healthcheck no painel do serviço.

## Backup (RNF10)

O requisito pede backup diário. No Railway isso depende dos backups do serviço Postgres, cuja disponibilidade varia com o plano. Confirmar o que o plano do grupo oferece; sem backup automático, a alternativa é um `pg_dump` agendado. Nada está configurado.

## Cuidados

- `SECRET_KEY` e senhas nunca entram no repositório.
- HSTS fica ligado por um ano quando `DEBUG=False`. Em domínio `*.up.railway.app` isso não traz problema; em domínio próprio, só mantenha se o site for ficar sempre em HTTPS.
- O banco local `db.sqlite3` não vai para produção. O Postgres começa vazio.
- `python manage.py check --deploy` ainda mostra três avisos (subdomínios e preload do HSTS, e tamanho da chave quando ela é fraca). Nenhum impede a demo.
