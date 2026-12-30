# Guia de manutenção do GAB-Bot

## Infraestrutura

O deploy do repositório usa Docker e Fly.io. O `fly.toml` configura `DB_PATH=/data/rpg_bot.db` e monta o volume persistente `rpg_data` em `/data`. O workflow `.github/workflows/fly-deploy.yml` publica a aplicação ao enviar alterações para `main` ou `master`.

Configure os segredos fora do código:

- `DISCORD_TOKEN` como secret da aplicação no Fly.io.
- `FLY_API_TOKEN` como secret do GitHub Actions para o deploy. Prefira um token Fly de deploy restrito a este app e com prazo curto. Crie-o com `fly tokens create deploy --app rpg-role-bot --name "github-actions-rpg-role-bot" --expiry 90d`.

No GitHub, abra **Settings → Secrets and variables → Actions → Repository secrets → New repository secret** e salve o valor completo do token em `FLY_API_TOKEN`. O token começa com `FlyV1 `; guarde esse prefixo e o espaço ao copiar. Não o envie em mensagens, não o coloque em `.env`, `fly.toml`, workflows ou no Git.

O workflow `.github/workflows/fly-deploy.yml` executa `flyctl deploy` ao receber pushes em `main` ou `master`. As actions e a versão do `flyctl` estão fixadas, o checkout não persiste credenciais do Git e o token só é exposto ao passo de deploy. Tokens com validade curta precisam ser renovados antes de expirar e atualizados no secret do GitHub.

Não coloque tokens no `fly.toml`, no repositório ou em mensagens de log. O `.env` local e arquivos `.db` estão ignorados pelo Git.

## Banco e migração

O SQLite guarda as fichas em `character_sheets`, a seleção ativa em `active_sheets`, perícias em `sheet_skills`, magias em `sheet_spells` e inventário, talentos e habilidades em tabelas próprias. Ao iniciar, `db_manager.init_db()` cria as tabelas novas e acrescenta CA, iniciativa, classe, subclasse, link de imagem e dano de magia quando necessário. A migração legada preserva atributos e HP e seleciona a ficha migrada. A tabela antiga não é removida.

No Fly.io, mantenha o volume persistente montado em `/data`; não remova o volume `rpg_data`, pois ele contém as fichas dos jogadores.

## Código

- `bot.py`: conexão Discord e comandos.
- `db_manager.py`: operações SQLite, migração e validação dos campos.
- `dice_logic.py`: interpretação e cálculo de rolagens.
- `documentacao/Guia_do_Jogador.md`: comandos disponíveis.

O prefixo atual é `apk `. Os comandos `set`, `hp`, `roll` e `sheet` usam a ficha ativa do jogador.
