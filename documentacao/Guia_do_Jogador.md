# 🎲 RPG-Role-Bot: Guia completo de comandos

O prefixo dos comandos é `apk`. Os comandos de personagem, status, perícias, magias, itens, talentos e habilidades usam a **ficha ativa** do jogador. Crie ou selecione uma ficha antes de cadastrar dados nela.

## Fichas de personagem

Os grupos aceitam nomes em português e inglês (`ficha`/`char`).

| Comando | O que faz |
| --- | --- |
| `apk ficha` ou `apk char` | Mostra ajuda rápida de fichas. |
| `apk ficha criar <nome>` (`apk char create`) | Cria uma ficha e a seleciona. O nome aceita até 80 caracteres. |
| `apk fichas`, `apk ficha listar` ou `apk char list` | Lista suas fichas e indica a ativa. |
| `apk ficha usar <nome>` (`apk char switch`) | Seleciona uma ficha existente. Também aceita `selecionar`. |
| `apk ficha renomear <nome atual> | <novo nome>` (`apk char rename`) | Renomeia uma ficha. |
| `apk ficha remover <nome>` (`apk char delete`) | Remove a ficha. Também aceita `excluir`. |
| `apk ficha imagem <link>` (`apk char image`) | Salva um link público de imagem na ficha ativa. |
| `apk ficha imagem` | Mostra o link salvo ou a instrução de uso. |
| `apk ficha imagem remover` | Remove a imagem da ficha ativa. |

Ao remover a ficha ativa, outra ficha existente passa a ser ativa. Se não houver outra, o próximo comando de ficha cria uma ficha padrão.

A imagem precisa ser acessível por um link direto `http://` ou `https://`. Ela aparece como miniatura no embed de `apk status` e `apk sheet`; cada personagem mantém sua própria imagem.

## Status, atributos e HP

`apk status` e `apk sheet` mostram apenas os dados básicos da ficha: atributos, HP, CA, iniciativa, nível, classe e subclasse. Os valores começam em 10 para atributos, HP máximo/atual e CA; iniciativa começa em 0.

Use `apk set <campo> <valor>` para editar os dados:

| Campo | Exemplo | Observação |
| --- | --- | --- |
| `for`, `des`, `con`, `int`, `sab`, `car` | `apk set for 16` | Define um atributo. |
| `hp` | `apk set hp 40` | Define HP máximo e atual. |
| `level` ou `lvl` | `apk set level 5` | Aceita nível de 1 a 20. |
| `ca` ou `ac` | `apk set ca 16` | Define Classe de Armadura. |
| `iniciativa` ou `ini` | `apk set iniciativa 2` | Define o bônus de iniciativa. |
| `classe` | `apk set classe Guerreiro` | Define a classe; pode ter espaços. |
| `subclasse` | `apk set subclasse Cavaleiro Arcano` | Define a subclasse; pode ter espaços. |

O bônus de proficiência depende do nível:

| Nível | Proficiência |
| --- | ---: |
| 1–4 | +2 |
| 5–8 | +3 |
| 9–12 | +4 |
| 13–16 | +5 |
| 17–20 | +6 |

- `apk hp -10` — aplica 10 de dano.
- `apk hp 5` — cura 5 HP.
- `apk hp 0` — mostra o HP atual.

O HP atual fica entre 0 e o HP máximo.

## Perícias

Os grupos `pericia`, `perícia`, `pericias`, `perícias` e `skill` consultam as perícias da ficha ativa. O bônus ao adicionar é opcional e começa em zero.

| Comando | O que faz |
| --- | --- |
| `apk pericia` ou `apk pericias` | Lista as perícias. |
| `apk pericia adicionar <nome> [bônus]` | Cadastra uma perícia; exemplo: `apk pericia adicionar Furtividade 5`. |
| `apk pericia editar <nome> <bônus>` | Altera o bônus; exemplo: `apk pericia editar Furtividade 7`. |
| `apk pericia renomear <nome atual> | <novo nome>` | Renomeia uma perícia. |
| `apk pericia remover <nome>` | Remove uma perícia. |
| `apk pericia rolar <nome>` | Rola 1d20 e soma o bônus salvo. `teste` também funciona no lugar de `rolar`. |

Os subcomandos também aceitam os nomes ingleses `add`, `edit`, `rename`, `remove`, `list` e `roll`. `apk pericia set <nome> <bônus>` também é alias para editar. Exemplo: `apk skill roll Atletismo`.

## Magias

Os grupos `magia`, `magias` e `spell` consultam as magias da ficha ativa. A lista é agrupada por nível, de 0 a 9. Nomes de magia podem conter espaços.

| Comando | O que faz |
| --- | --- |
| `apk magia` ou `apk magias` | Lista as magias e mostra o dano cadastrado, quando houver. |
| `apk magia adicionar <nível> <nome>` | Cadastra a magia. Exemplo: `apk magia adicionar 0 Luz`. |
| `apk magia adicionar <nível> <nome> | <dano>` | Cadastra a magia com expressão de dano. Exemplo: `apk magia adicionar 3 Bola de Fogo | 8d6`. |
| `apk magia dano <nome> | <expressão>` | Define ou altera o dano de uma magia já cadastrada. |
| `apk magia rolar <nome>` | Rola a expressão de dano salva para a magia. |
| `apk magia remover <nível> <nome>` | Remove a magia daquele nível. |
| `apk magia renomear <nome atual> | <novo nome>` | Renomeia uma magia. |
| `apk magia mover <nível atual> <novo nível> <nome>` | Muda o nível da magia. |

Os subcomandos aceitam também os nomes ingleses `add`, `damage`, `roll`, `remove`, `rename`, `move` e `list`. Uma magia sem dano pode ser consultada, mas `rolar` pede que o dano seja cadastrado primeiro.

## Itens, talentos e habilidades

Cada categoria tem sua própria lista. Use `Nome | descrição` para cadastrar texto; a descrição é opcional ao adicionar.

| Categoria e aliases | Consultar | Adicionar | Editar descrição | Remover |
| --- | --- | --- | --- | --- |
| Item: `item`, `itens`, `inventario`, `inventário` | `apk itens` | `apk itens adicionar Poção de Cura | 2 unidades` | `apk itens editar Poção de Cura | 3 unidades` | `apk itens remover Poção de Cura` |
| Talento: `talento`, `talentos` | `apk talentos` | `apk talentos adicionar Atacante Selvagem | descrição` | `apk talentos editar Atacante Selvagem | nova descrição` | `apk talentos remover Atacante Selvagem` |
| Habilidade: `habilidade`, `habilidades` | `apk habilidades` | `apk habilidades adicionar Segundo Fôlego | recupera vigor` | `apk habilidades editar Segundo Fôlego | novo texto` | `apk habilidades remover Segundo Fôlego` |

As categorias também aceitam os subcomandos `listar`, `list`, `adicionar`, `add`, `editar`, `edit`, `remover` e `remove`. O nome identifica cada entrada dentro da categoria e não pode se repetir na mesma ficha.

## Rolagens de dados

- `apk d20+for` — rolagem direta; também funciona com expressões como `apk 2d10+5`.
- `apk roll 2d8+for+int` — usa o comando explícito `roll`.
- `apk adv d20+for` — rola com vantagem e mantém o maior d20. `vantagem` também funciona no lugar de `adv`.
- `apk roll 2d20+for` — `2d20` é tratado como vantagem. Para somar dois d20 independentes, use `apk roll d20+d20+for`.
- `apk roll d100+prof` — pode usar `prof`, que soma a proficiência da ficha.
- `apk roll (d20+for)/2` — expressões aceitam parênteses e operações aritméticas básicas.

As expressões aceitam dados (`d20`, `2d8`), números, atributos (`for`, `des`, `con`, `int`, `sab`, `car`) e `prof`. Cada rolagem aceita até 10.000 dados, dados com até 1.000.000.000 lados e expressões com até 500 caracteres. Resultados mostram os dados rolados, bônus e total.

## Rolagem inicial de atributos

- `apk rola-inicial` — faz sete rolagens de 4d6; em cada uma, soma os três maiores resultados e descarta o menor. Distribua os sete totais como preferir segundo as regras da mesa.
- `apk rolainicial` e `apk atributos-iniciais` são aliases.
