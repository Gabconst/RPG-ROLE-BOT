# 🎲 RPG-Role-Bot: Guia do Jogador (D&D 5e)

Este bot foi criado para facilitar suas rolagens e o controle da sua ficha durante nossas sessões de RPG. O comando/prefixo principal é `apk`.

---

## ⚔️ Comandos de Rolagem

Você pode rolar dados de duas formas:

1. **Atalho Direto:** Basta digitar `apk` seguido da expressão.
   - Exemplo: `apk d20+for`
   - Exemplo: `apk 2d10+5`

2. **Comando Explícito:**
   - Exemplo: `apk roll 1d20+des`

*O bot entende bônus de atributos automaticamente se você configurou sua ficha (use `for`, `des`, `con`, `int`, `sab`, `car`).*

---

## 📝 Gerenciamento de Ficha

Antes do combate, configure seus atributos básicos (valores de 1 a 20):

- **Definir Atributo:** `apk set [atributo] [valor]`
  - Atributos aceitos: `for`, `des`, `con`, `int`, `sab`, `car`.
  - Exemplo: `apk set for 16` (O bot calculará o bônus de +3 automaticamente).

- **Ver sua Ficha:** `apk sheet`
  - Mostra todos os seus bônus atuais e sua vida.

---

## ❤️ Controle de Vida (HP)

- **Definir Vida Máxima:** `apk set hp [valor]`
  - Exemplo: `apk set hp 40`
- **Receber Dano:** `apk hp -[valor]`
  - Exemplo: `apk hp -10` (Tira 10 de vida).
- **Receber Cura:** `apk hp [valor]`
  - Exemplo: `apk hp 5` (Cura 5 de vida).

---

*Bom jogo e que os deuses dos dados estejam a seu favor!*
