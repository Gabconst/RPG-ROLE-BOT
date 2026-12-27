# 🎲 RPG-Role-Bot (GAB-Bot)

![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)
![Discord.py](https://img.shields.io/badge/discord.py-2.0%2B-orange)
![License](https://img.shields.io/badge/license-MIT-green)

O **RPG-Role-Bot** (também conhecido como **GAB-Bot**) é um assistente completo para jogadores de D&D 5e no Discord. Ele automatiza rolagens de dados, gerencia fichas de personagens e controla pontos de vida (HP) de forma simples e intuitiva.

## 🚀 Objetivo
O projeto nasceu da necessidade de simplificar as sessões de RPG, permitindo que os jogadores foquem na história enquanto o bot cuida da matemática dos atributos e das rolagens complexas.

## ✨ Funcionalidades

- **🎲 Rolagens Inteligentes:** Suporte para dados (ex: `1d20+5`) e integração automática com atributos da ficha (ex: `d20+for`).
- **📝 Fichas de Personagem:** Várias fichas por jogador, com seleção da ficha ativa, atributos, HP, perícias e magias de nível 0 a 9.
- **❤️ Gestão de HP:** Controle dinâmico de vida máxima, dano e cura.
- **📦 Banco de Dados:** Utiliza SQLite para garantir que os dados dos jogadores não sejam perdidos após reinicializações.
- **🛡️ Segurança:** Configuração via variáveis de ambiente (`.env`).

## 🛠️ Tecnologias Utilizadas

- **Python 3.10+**
- **Discord.py:** Biblioteca principal para integração com a API do Discord.
- **SQLite:** Banco de dados leve e eficiente para persistência.
- **Python-dotenv:** Gerenciamento de segredos e tokens.

## 📂 Estrutura do Projeto

- `bot.py`: O coração do bot, gerenciando comandos e eventos do Discord.
- `db_manager.py`: Módulo responsável por toda a comunicação com o banco de dados e cálculos de modificadores.
- `dice_logic.py`: Motor de processamento de expressões de dados e Regex.
- `documentacao/`: Guias detalhados para jogadores e administradores.
- `requirements.txt`: Lista de dependências do projeto.

## 🔧 Instalação e Execução

### Pré-requisitos
- Python 3.10 ou superior.
- Um Token de Bot do Discord (obtido no [Discord Developer Portal](https://discord.com/developers/applications)).

### Passo a Passo

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/Gabconst/RPG-ROLE-BOT.git
   cd RPG-ROLE-BOT
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure as variáveis de ambiente:**
   Crie um arquivo `.env` na raiz do projeto:
   ```env
   DISCORD_TOKEN=seu_token_aqui
   ```

4. **Inicie o bot:**
   ```bash
   python3 bot.py
   ```

## 🎮 Comandos Principais

O prefixo padrão é `apk`.

| Comando | Descrição | Exemplo |
| :--- | :--- | :--- |
| `roll` | Rola dados (suporta atributos) | `apk roll d20+for` ou `apk d20+for` |
| `adv` | Rola com vantagem, mantendo o maior d20 | `apk adv d20+for` |
| `set` | Define valor de um atributo | `apk set for 16` |
| `hp` | Ajusta vida (cura ou dano) | `apk hp -10` |
| `sheet` | Mostra a ficha completa | `apk sheet` |
| `fichas` | Lista suas fichas e mostra qual está ativa | `apk fichas` |
| `ficha` | Cria, seleciona, renomeia ou remove ficha | `apk ficha criar Dustin` |
| `pericia` | Gerencia perícias da ficha ativa | `apk pericia adicionar Atletismo 5` |
| `magia` | Gerencia magias por nível de 0 a 9 | `apk magia adicionar 3 Bola de Fogo` |

### Referência rápida

**Ficha e seleção**

```text
apk ficha criar Dustin Roins
apk fichas
apk ficha usar Dustin Roins
apk ficha renomear Dustin Roins | Dustin
apk ficha remover Dustin
apk sheet
```

**Atributos, nível e HP**

```text
apk set for 18
apk set des 14
apk set con 16
apk set int 12
apk set sab 10
apk set car 8
apk set level 5
apk set hp 30
apk hp -5
apk hp 8
```

`apk set level` aceita níveis de 1 a 20. O nível determina proficiência: 1–4 +2, 5–8 +3, 9–12 +4, 13–16 +5 e 17–20 +6. Use `prof` para somar esse bônus em uma rolagem.

**Perícias**

```text
apk pericia adicionar Atletismo 5
apk pericia editar Atletismo 7
apk pericia listar
apk pericia renomear Atletismo | Escalada
apk pericia remover Escalada
```

**Magias**

```text
apk magia adicionar 0 Luz
apk magia adicionar 3 Bola de Fogo
apk magia listar
apk magia renomear Bola de Fogo | Relâmpago
apk magia mover 3 4 Relâmpago
apk magia remover 4 Relâmpago
```

**Rolagens**

```text
apk roll d20+for
apk d20+for
apk roll 2d8+for+int
apk roll 50d4
apk roll d100+prof
apk adv d20+for+prof
apk 2d20+for
```

Vantagem mantém o maior de dois d20. Use `d20+d20` para somar dois d20. As rolagens mostram cada dado individualmente, os bônus e o total; expressões longas podem aparecer em mensagens separadas.

*Para instruções detalhadas, consulte o [Guia do Jogador](documentacao/Guia_do_Jogador.md).*

## 📄 Licença
Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

---
Desenvolvido com por [Gabconst](https://github.com/Gabconst)
