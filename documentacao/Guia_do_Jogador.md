# 🎲 RPG-Role-Bot: Guia do Jogador

O prefixo dos comandos é `apk`. As fichas, perícias e magias ficam salvas e são separadas por jogador.

## Fichas de personagem

- `apk ficha criar <nome>` — cria uma ficha e a deixa ativa.
- `apk fichas` — lista todas as suas fichas e indica a ficha ativa.
- `apk ficha usar <nome>` — troca a ficha ativa. Também funciona com `apk char switch <nome>`.
- `apk ficha renomear <nome atual> | <novo nome>` — renomeia uma ficha.
- `apk ficha remover <nome>` — remove uma ficha.
- `apk sheet` — mostra atributos, HP, perícias e magias da ficha ativa.

Os comandos antigos `apk set`, `apk hp`, `apk roll` e a rolagem direta continuam usando a ficha ativa.

## Atributos e HP

- `apk set for 16` — define FOR. Atributos aceitos: `for`, `des`, `con`, `int`, `sab`, `car`.
- `apk set level 5` — define o nível do personagem (1 a 20). `apk set lvl 5` também funciona.
- `apk set hp 40` — define HP máximo e HP atual.
- `apk hp -10` — recebe 10 de dano.
- `apk hp 5` — recupera 5 de HP.

A ficha mostra o bônus de proficiência calculado pelo nível. Use `prof` em uma rolagem para somá-lo.

| Nível | Proficiência |
|---|---:|
| 1–4 | +2 |
| 5–8 | +3 |
| 9–12 | +4 |
| 13–16 | +5 |
| 17–20 | +6 |

## Perícias

As perícias pertencem à ficha ativa. O bônus é opcional e começa em zero.

- `apk pericia adicionar Atletismo`
- `apk pericia adicionar Furtividade 5`
- `apk pericia editar Furtividade 7` — altera o bônus de uma perícia já cadastrada.
- `apk pericia listar` (ou `apk pericia`)
- `apk pericia remover Atletismo`
- `apk pericia renomear Atletismo | Escalada`

Também são aceitos os nomes em inglês `skill`, `add`, `edit`, `list`, `remove` e `rename`.

## Magias

Informe o nível de 0 a 9 ao adicionar a magia. As magias aparecem agrupadas por nível na ficha.

- `apk magia adicionar 0 Luz`
- `apk magia adicionar 3 Bola de Fogo`
- `apk magia listar` (ou `apk magia`)
- `apk magia remover 3 Bola de Fogo`
- `apk magia renomear Bola de Fogo | Relâmpago`
- `apk magia mover 3 4 Bola de Fogo` — altera o nível registrado.

Também são aceitos os nomes em inglês `spell`, `add`, `list`, `remove`, `rename` e `move`.

## Rolagens

- `apk d20+for` — atalho direto.
- `apk roll 2d10+5` — comando explícito.
- `apk adv d20+for` — rola dois d20, mantém o maior e soma FOR. Também funciona com `apk adv 2d20+for`.
- `apk roll 2d20+for` — atalho equivalente, mantém o maior d20. Para somar dois d20, use `apk roll d20+d20+for`.
- `apk roll 2d8+for+int` — soma todos os dados e modificadores informados.
- `apk roll 50d8+for` — suporta grandes quantidades de dados.
- `apk roll d50+5`, `apk roll d100+prof` — aceita diferentes quantidades de lados e bônus numéricos.

As expressões podem combinar dados, bônus numéricos, atributos e `prof`. A resposta mostra cada dado rolado individualmente, separa os bônus e o total, e não exibe a expressão aritmética intermediária. Rolagens longas são divididas em mensagens. Por segurança, cada rolagem aceita até 10.000 dados e dados de até 1.000.000.000 lados.
