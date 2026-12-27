import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import db_manager
import dice_logic

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='apk ', intents=intents)

async def send_text_chunks(ctx, text: str, limit: int = 1800):
    """Envia listas longas em mensagens que respeitam o limite do Discord."""
    remaining = text
    while remaining:
        if len(remaining) <= limit:
            await ctx.send(remaining)
            return
        split_at = remaining.rfind('\n', 0, limit)
        if split_at <= 0:
            split_at = limit
        await ctx.send(remaining[:split_at])
        remaining = remaining[split_at:].lstrip('\n')

@bot.event
async def on_ready():
    db_manager.init_db()
    print(f'Bot conectado como {bot.user}')

# --- Comandos de Ficha (Multi-personagem) ---
@bot.group(name='char', aliases=['ficha'], invoke_without_command=True)
async def char_group(ctx):
    await ctx.send('Use `apk ficha criar <nome>`, `apk fichas` ou `apk ficha usar <nome>`.')

@char_group.command(name='create', aliases=['criar'])
async def char_create(ctx, *, name: str):
    success, message = db_manager.create_character(ctx.author.id, name)
    await ctx.send(message)

@char_group.command(name='list', aliases=['listar'])
async def char_list(ctx):
    chars = db_manager.list_characters(ctx.author.id)
    if not chars:
        await ctx.send('Você não possui nenhuma ficha. Use `apk char create <nome>` para começar.')
        return

    msg = "**📋 Suas Fichas:**\n"
    for _, name, is_active in chars:
        status = " (Ativa) ✅" if is_active else ""
        msg += f"- {name}{status}\n"
    await send_text_chunks(ctx, msg)

@bot.command(name='fichas')
async def list_sheets_shortcut(ctx):
    await char_list(ctx)

@char_group.command(name='switch', aliases=['usar', 'selecionar'])
async def char_switch(ctx, *, name: str):
    success, message = db_manager.switch_active_character(ctx.author.id, name)
    await ctx.send(message)

@char_group.command(name='rename', aliases=['renomear'])
async def char_rename(ctx, *, names: str):
    if '|' not in names:
        await ctx.send('Use `apk char rename <nome atual> | <novo nome>`.')
        return
    old_name, new_name = (part.strip() for part in names.split('|', 1))
    try:
        changed = db_manager.rename_sheet(ctx.author.id, old_name, new_name)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    await ctx.send('✅ Ficha renomeada.' if changed else '❌ Não foi possível renomear. Confira os nomes e tente outro nome.')

@char_group.command(name='delete', aliases=['remover', 'excluir'])
async def char_delete(ctx, *, name: str):
    if db_manager.delete_sheet(ctx.author.id, name):
        await ctx.send(f'✅ Ficha **{name.strip()}** removida.')
    else:
        await ctx.send('❌ Ficha não encontrada.')

# --- Comandos de Perícias ---
@bot.group(name='skill', aliases=['pericia', 'perícia'], invoke_without_command=True)
async def skill_group(ctx):
    await ctx.send('Use `apk pericia adicionar <nome> [bônus]`, `apk pericia editar <nome> <bônus>`, `apk pericia remover <nome>`, `apk pericia renomear <nome atual> | <novo nome>` ou `apk pericia listar`.')

@skill_group.command(name='add', aliases=['adicionar'])
async def skill_add(ctx, *, details: str):
    name = details.strip()
    bonus = 0
    parts = name.rsplit(maxsplit=1)
    if len(parts) == 2:
        try:
            bonus = int(parts[1])
            name = parts[0]
        except ValueError:
            pass
    char = db_manager.get_active_character(ctx.author.id)
    try:
        added = db_manager.add_skill(char[0], name, bonus)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    if added:
        await ctx.send(f'✅ Perícia **{name.title()}** ({bonus:+}) adicionada à ficha de **{char[2]}**.')
    else:
        await ctx.send(f'❌ Perícia já cadastrada na ficha de **{char[2]}**.')

@skill_group.command(name='remove', aliases=['remover'])
async def skill_remove(ctx, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    if db_manager.remove_skill(char[0], name):
        await ctx.send(f'✅ Perícia **{name.title()}** removida da ficha de **{char[2]}**.')
    else:
        await ctx.send(f'❌ Perícia não encontrada na ficha de **{char[2]}**.')

@skill_group.command(name='list', aliases=['listar'])
async def skill_list(ctx):
    char = db_manager.get_active_character(ctx.author.id)
    skills = db_manager.get_skills(char[0])
    if not skills:
        await ctx.send(f'A ficha de **{char[2]}** não possui perícias.')
        return

    msg = f"**📜 Perícias de {char[2]}:**\n"
    for name, bonus in skills:
        msg += f"- {name}: {bonus:+}\n"
    await send_text_chunks(ctx, msg)

@skill_group.command(name='rename', aliases=['renomear'])
async def skill_rename(ctx, *, names: str):
    if '|' not in names:
        await ctx.send('Use `apk skill rename <nome atual> | <novo nome>`.')
        return
    old_name, new_name = (part.strip() for part in names.split('|', 1))
    char = db_manager.get_active_character(ctx.author.id)
    try:
        changed = db_manager.rename_skill(char[0], old_name, new_name)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    await ctx.send('✅ Perícia renomeada.' if changed else '❌ Não foi possível renomear. Confira os nomes e se a perícia já existe.')

@skill_group.command(name='edit', aliases=['editar', 'set'])
async def skill_edit(ctx, *, details: str):
    parts = details.rsplit(maxsplit=1)
    if len(parts) != 2:
        await ctx.send('Use `apk pericia editar <nome> <bônus>`.')
        return
    name = parts[0].strip()
    try:
        bonus = int(parts[1])
    except ValueError:
        await ctx.send('O bônus precisa ser um número inteiro.')
        return
    char = db_manager.get_active_character(ctx.author.id)
    if db_manager.update_skill_bonus(char[0], name, bonus):
        await ctx.send(f'✅ Bônus de **{name}** atualizado para **{bonus:+}**.')
    else:
        await ctx.send(f'❌ Perícia não encontrada na ficha de **{char[2]}**.')

# --- Comandos de Magias ---
@bot.group(name='spell', aliases=['magia'], invoke_without_command=True)
async def spell_group(ctx):
    await ctx.send('Use `apk magia adicionar <nível 0-9> <nome>`, `apk magia remover <nível> <nome>`, `apk magia renomear <nome atual> | <novo nome>`, `apk magia mover <nível atual> <novo nível> <nome>` ou `apk magia listar`.')

@spell_group.command(name='add', aliases=['adicionar'])
async def spell_add(ctx, level: int, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    try:
        added = db_manager.add_spell(char[0], level, name)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    if added:
        await ctx.send(f'✨ Magia **{name.title()}** (Nível {level}) adicionada à ficha de **{char[2]}**.')
    else:
        await ctx.send(f'❌ Essa magia já está cadastrada na ficha de **{char[2]}**.')

@spell_group.command(name='remove', aliases=['remover'])
async def spell_remove(ctx, level: int, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    if db_manager.remove_spell(char[0], level, name):
        await ctx.send(f'✅ Magia **{name.title()}** (Nível {level}) removida da ficha de **{char[2]}**.')
    else:
        await ctx.send(f'❌ Magia não encontrada no Nível {level} da ficha de **{char[2]}**.')

@spell_group.command(name='list', aliases=['listar'])
async def spell_list(ctx):
    char = db_manager.get_active_character(ctx.author.id)
    spells = db_manager.get_spells(char[0])
    if not spells:
        await ctx.send(f'A ficha de **{char[2]}** não possui magias.')
        return

    msg = f"**📖 Grimório de {char[2]}:**\n"
    current_level = -1
    for level, name in spells:
        if level != current_level:
            msg += f"\n**Nível {level}:**\n"
            current_level = level
        msg += f"- {name}\n"
    await send_text_chunks(ctx, msg)

@spell_group.command(name='rename', aliases=['renomear'])
async def spell_rename(ctx, *, names: str):
    if '|' not in names:
        await ctx.send('Use `apk spell rename <nome atual> | <novo nome>`.')
        return
    old_name, new_name = (part.strip() for part in names.split('|', 1))
    char = db_manager.get_active_character(ctx.author.id)
    try:
        changed = db_manager.rename_spell(char[0], old_name, new_name)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    await ctx.send('✅ Magia renomeada.' if changed else '❌ Não foi possível renomear. Confira os nomes e se a magia já existe.')

@spell_group.command(name='move', aliases=['mover'])
async def spell_move(ctx, old_level: int, new_level: int, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    try:
        moved = db_manager.move_spell(char[0], old_level, new_level, name)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    await ctx.send('✅ Nível da magia atualizado.' if moved else '❌ Magia não encontrada nesse nível.')

# --- Comandos Existentes (Atualizados) ---
async def send_roll_result(destination, character, details, total, advantage=False):
    mode = ' com vantagem' if advantage else ''
    await destination.send(f'🎲 **{character[2]}** rolou{mode}.')
    await send_text_chunks(destination, f'{details}\n**Total: {total}**')

@bot.command(name='roll')
async def roll(ctx, *, expression: str):
    char = db_manager.get_active_character(ctx.author.id)
    rolled, total = dice_logic.roll_dice(expression, char)

    if rolled:
        await send_roll_result(ctx, char, rolled, total)
    else:
        await ctx.send(f'❌ Erro na rolagem: {total}')

@bot.command(name='adv', aliases=['vantagem'])
async def roll_with_advantage(ctx, *, expression: str):
    char = db_manager.get_active_character(ctx.author.id)
    rolled, total = dice_logic.roll_dice(expression, char, advantage=True)
    if rolled:
        await send_roll_result(ctx, char, rolled, total, advantage=True)
    else:
        await ctx.send(f'❌ Erro na rolagem: {total}')

@bot.command(name='set')
async def set_attr(ctx, attr: str, value: int):
    valid_attrs = {
        'for': 'strength',
        'des': 'dexterity',
        'con': 'constitution',
        'int': 'intelligence',
        'sab': 'wisdom',
        'car': 'charisma',
        'hp': 'hp_max',
        'level': 'level',
        'lvl': 'level',
    }

    attr = attr.lower()
    if attr in valid_attrs:
        if valid_attrs[attr] == 'level' and not 1 <= value <= 20:
            await ctx.send('❌ O nível do personagem deve estar entre 1 e 20.')
            return
        db_manager.update_active_character(ctx.author.id, valid_attrs[attr], value)
        if attr == 'hp':
            db_manager.update_active_character(ctx.author.id, 'hp_current', value)

        char = db_manager.get_active_character(ctx.author.id)
        if valid_attrs[attr] == 'level':
            bonus = db_manager.get_proficiency_bonus(value)
            await ctx.send(f'✅ Nível da ficha **{char[2]}** definido para **{value}**. Proficiência: **{bonus:+}**.')
        else:
            await ctx.send(f'✅ **{attr.upper()}** definido para **{value}** na ficha **{char[2]}**.')
    else:
        await ctx.send(f'❌ Atributo inválido. Use: {", ".join(valid_attrs.keys())}')

@bot.command(name='hp')
async def adjust_hp(ctx, delta: int):
    char = db_manager.get_active_character(ctx.author.id)

    current_hp = char[11]
    max_hp = char[10]
    new_hp = max(0, min(max_hp, current_hp + delta))

    db_manager.update_active_character(ctx.author.id, 'hp_current', new_hp)

    if delta < 0:
        await ctx.send(f'💥 **{char[2]}** recebeu **{-delta}** de dano! HP: {current_hp} -> **{new_hp}**/{max_hp}')
    elif delta > 0:
        await ctx.send(f'💖 **{char[2]}** curou **{delta}** de vida! HP: {current_hp} -> **{new_hp}**/{max_hp}')
    else:
        await ctx.send(f'❤️ HP de **{char[2]}**: **{new_hp}**/{max_hp}')

@bot.command(name='sheet')
async def show_sheet(ctx):
    char = db_manager.get_active_character(ctx.author.id)
    skills = db_manager.get_skills(char[0])
    spells = db_manager.get_spells(char[0])

    embed = discord.Embed(title=f"📜 Ficha: {char[2]}", color=discord.Color.blue())
    embed.add_field(name="💪 FOR", value=f"{char[4]} ({db_manager.get_modifier(char[4]):+})", inline=True)
    embed.add_field(name="🏃 DES", value=f"{char[5]} ({db_manager.get_modifier(char[5]):+})", inline=True)
    embed.add_field(name="🛡️ CON", value=f"{char[6]} ({db_manager.get_modifier(char[6]):+})", inline=True)
    embed.add_field(name="🧠 INT", value=f"{char[7]} ({db_manager.get_modifier(char[7]):+})", inline=True)
    embed.add_field(name="🧘 SAB", value=f"{char[8]} ({db_manager.get_modifier(char[8]):+})", inline=True)
    embed.add_field(name="✨ CAR", value=f"{char[9]} ({db_manager.get_modifier(char[9]):+})", inline=True)
    embed.add_field(name="❤️ HP", value=f"{char[11]}/{char[10]}", inline=False)
    embed.add_field(
        name="🎖️ Nível / Proficiência",
        value=f"Nível {char[12]} · Proficiência {db_manager.get_proficiency_bonus(char[12]):+}",
        inline=False,
    )

    await ctx.send(embed=embed)
    skill_lines = [f'• {name}: {bonus:+}' for name, bonus in skills]
    await send_text_chunks(ctx, f"**📜 Perícias de {char[2]}:**\n" + (
        '\n'.join(skill_lines) if skill_lines else 'Nenhuma perícia cadastrada.'
    ))
    spell_lines = [f'• Nível {level}: {name}' for level, name in spells]
    await send_text_chunks(ctx, f"**📖 Magias de {char[2]}:**\n" + (
        '\n'.join(spell_lines) if spell_lines else 'Nenhuma magia cadastrada.'
    ))

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    content = message.content.strip()
    if content.lower().startswith('apk'):
        ctx = await bot.get_context(message)
        if ctx.command:
            await bot.invoke(ctx)
            return

        expression = content[3:].strip()
        if expression:
            char = db_manager.get_active_character(message.author.id)
            rolled, total = dice_logic.roll_dice(expression, char)
            if rolled:
                await send_roll_result(message.channel, char, rolled, total)
                return

if __name__ == '__main__':
    if not TOKEN:
        print("ERRO: DISCORD_TOKEN não encontrado.")
    else:
        bot.run(TOKEN)
