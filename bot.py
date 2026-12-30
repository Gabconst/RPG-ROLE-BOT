import os
import random
from urllib.parse import urlparse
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

@char_group.command(name='image', aliases=['imagem'])
async def char_image(ctx, *, image_url: str = ''):
    char = db_manager.get_active_character(ctx.author.id)
    image_url = image_url.strip()
    if not image_url:
        if char[17]:
            await ctx.send(f'🖼️ Imagem da ficha **{char[2]}**: {char[17]}')
        else:
            await ctx.send('Use `apk ficha imagem <link direto da imagem>` ou `apk ficha imagem remover`.')
        return
    if image_url.lower() in {'remover', 'remove'}:
        db_manager.update_active_character(ctx.author.id, 'image_url', '')
        await ctx.send(f'✅ Imagem removida da ficha **{char[2]}**.')
        return
    parsed = urlparse(image_url)
    if parsed.scheme not in {'http', 'https'} or not parsed.netloc or len(image_url) > 2048:
        await ctx.send('❌ Envie um link público de imagem começando com `http://` ou `https://`.')
        return
    db_manager.update_active_character(ctx.author.id, 'image_url', image_url)
    await ctx.send(f'✅ Imagem salva na ficha **{char[2]}**.')

# --- Comandos de Perícias ---
@bot.group(name='skill', aliases=['pericia', 'perícia', 'pericias', 'perícias'], invoke_without_command=True)
async def skill_group(ctx):
    await skill_list(ctx)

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

@skill_group.command(name='roll', aliases=['rolar', 'teste'])
async def skill_roll(ctx, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    skill = db_manager.get_skill(char[0], name)
    if not skill:
        await ctx.send(f'❌ Não encontrei a perícia **{name}** na ficha de **{char[2]}**.')
        return
    details, total = dice_logic.roll_dice(f'd20+{skill[1]}', char)
    await ctx.send(f'🎲 **{char[2]}** testa **{skill[0]}** ({skill[1]:+}).\n{details}\n**Total: {total}**')

# --- Comandos de Magias ---
@bot.group(name='spell', aliases=['magia', 'magias'], invoke_without_command=True)
async def spell_group(ctx):
    await spell_list(ctx)

@spell_group.command(name='add', aliases=['adicionar'])
async def spell_add(ctx, level: int, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    spell_name, damage = (part.strip() for part in name.split('|', 1)) if '|' in name else (name.strip(), '')
    if damage:
        valid, error = dice_logic.roll_dice(damage, char)
        if not valid:
            await ctx.send(f'❌ Expressão de dano inválida: {error}')
            return
    try:
        added = db_manager.add_spell(char[0], level, spell_name, damage)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    if added:
        suffix = f' · dano `{damage}`' if damage else ''
        await ctx.send(f'✨ Magia **{spell_name.title()}** (Nível {level}{suffix}) adicionada à ficha de **{char[2]}**.')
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
    for level, name, damage in spells:
        if level != current_level:
            msg += f"\n**Nível {level}:**\n"
            current_level = level
        suffix = f' · dano `{damage}`' if damage else ''
        msg += f"- {name}{suffix}\n"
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

@spell_group.command(name='roll', aliases=['rolar'])
async def spell_roll(ctx, *, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    spell = db_manager.get_spell(char[0], name)
    if not spell:
        await ctx.send(f'❌ Magia **{name}** não encontrada na ficha de **{char[2]}**.')
        return
    if not spell[2]:
        await ctx.send(f'❌ A magia **{spell[1]}** ainda não tem dano cadastrado. Use `apk magia dano {spell[1]} | 8d6`.')
        return
    details, total = dice_logic.roll_dice(spell[2], char)
    if details:
        await ctx.send(f'✨ Dano de **{spell[1]}** (`{spell[2]}`):\n{details}\n**Total: {total}**')
    else:
        await ctx.send(f'❌ Expressão de dano inválida: {total}')

@spell_group.command(name='damage', aliases=['dano'])
async def spell_damage(ctx, *, details: str):
    if '|' not in details:
        await ctx.send('Use `apk magia dano <nome> | <expressão>`, por exemplo `apk magia dano Bola de Fogo | 8d6`.')
        return
    name, expression = (part.strip() for part in details.split('|', 1))
    char = db_manager.get_active_character(ctx.author.id)
    checked, result = dice_logic.roll_dice(expression, char)
    if not checked:
        await ctx.send(f'❌ Expressão de dano inválida: {result}')
        return
    if db_manager.set_spell_damage(char[0], name, expression):
        await ctx.send(f'✅ Dano de **{name}** salvo como `{expression}`. Role com `apk magia rolar {name}`.')
    else:
        await ctx.send(f'❌ Magia **{name}** não encontrada.')

# --- Categorias da ficha: telas separadas para inventário, talentos e habilidades ---
async def add_character_entry(ctx, collection: str, label: str, details: str):
    name, description = (part.strip() for part in details.split('|', 1)) if '|' in details else (details.strip(), '')
    char = db_manager.get_active_character(ctx.author.id)
    try:
        added = db_manager.add_entry(char[0], collection, name, description)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    await ctx.send(f'✅ {label} **{name}** adicionado à ficha de **{char[2]}**.' if added else f'❌ **{name}** já está cadastrado.')

async def list_character_entries(ctx, collection: str, label: str, emoji: str):
    char = db_manager.get_active_character(ctx.author.id)
    entries = db_manager.get_entries(char[0], collection)
    if not entries:
        await ctx.send(f'A ficha de **{char[2]}** não possui {label.lower()}.')
        return
    lines = [f'{emoji} **{label} de {char[2]}:**']
    for name, description in entries:
        lines.append(f'• **{name}**' + (f' — {description}' if description else ''))
    await send_text_chunks(ctx, '\n'.join(lines))

async def remove_character_entry(ctx, collection: str, label: str, name: str):
    char = db_manager.get_active_character(ctx.author.id)
    removed = db_manager.remove_entry(char[0], collection, name)
    await ctx.send(f'✅ {label} **{name}** removido.' if removed else f'❌ {label} **{name}** não encontrado.')

async def edit_character_entry(ctx, collection: str, label: str, details: str):
    if '|' not in details:
        await ctx.send(f'Use `apk {collection} editar <nome> | <nova descrição>`.')
        return
    name, description = (part.strip() for part in details.split('|', 1))
    char = db_manager.get_active_character(ctx.author.id)
    try:
        changed = db_manager.update_entry(char[0], collection, name, description)
    except ValueError as error:
        await ctx.send(f'❌ {error}')
        return
    await ctx.send(f'✅ Descrição de {label.lower()} **{name}** atualizada.' if changed else f'❌ {label} **{name}** não encontrado.')

@bot.group(name='item', aliases=['itens', 'inventario', 'inventário'], invoke_without_command=True)
async def item_group(ctx):
    await list_character_entries(ctx, 'item', 'Itens', '🎒')

@item_group.command(name='add', aliases=['adicionar'])
async def item_add(ctx, *, details: str):
    await add_character_entry(ctx, 'item', 'Item', details)

@item_group.command(name='list', aliases=['listar'])
async def item_list(ctx):
    await list_character_entries(ctx, 'item', 'Itens', '🎒')

@item_group.command(name='remove', aliases=['remover'])
async def item_remove(ctx, *, name: str):
    await remove_character_entry(ctx, 'item', 'Item', name)

@item_group.command(name='edit', aliases=['editar'])
async def item_edit(ctx, *, details: str):
    await edit_character_entry(ctx, 'item', 'Item', details)

@bot.group(name='talento', aliases=['talentos'], invoke_without_command=True)
async def talent_group(ctx):
    await list_character_entries(ctx, 'talent', 'Talentos', '🏅')

@talent_group.command(name='add', aliases=['adicionar'])
async def talent_add(ctx, *, details: str):
    await add_character_entry(ctx, 'talent', 'Talento', details)

@talent_group.command(name='list', aliases=['listar'])
async def talent_list(ctx):
    await list_character_entries(ctx, 'talent', 'Talentos', '🏅')

@talent_group.command(name='remove', aliases=['remover'])
async def talent_remove(ctx, *, name: str):
    await remove_character_entry(ctx, 'talent', 'Talento', name)

@talent_group.command(name='edit', aliases=['editar'])
async def talent_edit(ctx, *, details: str):
    await edit_character_entry(ctx, 'talent', 'Talento', details)

@bot.group(name='habilidade', aliases=['habilidades'], invoke_without_command=True)
async def ability_group(ctx):
    await list_character_entries(ctx, 'ability', 'Habilidades', '📜')

@ability_group.command(name='add', aliases=['adicionar'])
async def ability_add(ctx, *, details: str):
    await add_character_entry(ctx, 'ability', 'Habilidade', details)

@ability_group.command(name='list', aliases=['listar'])
async def ability_list(ctx):
    await list_character_entries(ctx, 'ability', 'Habilidades', '📜')

@ability_group.command(name='remove', aliases=['remover'])
async def ability_remove(ctx, *, name: str):
    await remove_character_entry(ctx, 'ability', 'Habilidade', name)

@ability_group.command(name='edit', aliases=['editar'])
async def ability_edit(ctx, *, details: str):
    await edit_character_entry(ctx, 'ability', 'Habilidade', details)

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
async def set_attr(ctx, attr: str, *, value: str):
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
        'ca': 'armor_class',
        'ac': 'armor_class',
        'ini': 'initiative',
        'iniciativa': 'initiative',
        'pp': 'passive_perception',
        'percep.pass': 'passive_perception',
        'ip': 'passive_investigation',
        'investigacao.pass': 'passive_investigation',
    }

    attr = attr.lower()
    text_attrs = {'classe': 'character_class', 'subclasse': 'subclass'}
    if attr in text_attrs:
        value = value.strip()
        if not value or len(value) > 80:
            await ctx.send('❌ O texto deve ter entre 1 e 80 caracteres.')
            return
        db_manager.update_active_character(ctx.author.id, text_attrs[attr], value)
        char = db_manager.get_active_character(ctx.author.id)
        await ctx.send(f'✅ **{attr.title()}** da ficha **{char[2]}** definida como **{value}**.')
        return
    if attr in valid_attrs:
        try:
            value = int(value)
        except ValueError:
            await ctx.send('❌ Esse status precisa ser um número inteiro.')
            return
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

@bot.command(name='sheet', aliases=['status'])
async def show_sheet(ctx):
    char = db_manager.get_active_character(ctx.author.id)

    embed = discord.Embed(title=f"📜 Ficha: {char[2]}", color=discord.Color.blue())
    embed.description = f"{char[15] or 'Classe não definida'}" + (f" · {char[16]}" if char[16] else '')
    if char[17]:
        embed.set_thumbnail(url=char[17])
    embed.add_field(name="💪 FOR", value=f"{char[4]} ({db_manager.get_modifier(char[4]):+})", inline=True)
    embed.add_field(name="🏃 DES", value=f"{char[5]} ({db_manager.get_modifier(char[5]):+})", inline=True)
    embed.add_field(name="🛡️ CON", value=f"{char[6]} ({db_manager.get_modifier(char[6]):+})", inline=True)
    embed.add_field(name="🧠 INT", value=f"{char[7]} ({db_manager.get_modifier(char[7]):+})", inline=True)
    embed.add_field(name="🧘 SAB", value=f"{char[8]} ({db_manager.get_modifier(char[8]):+})", inline=True)
    embed.add_field(name="✨ CAR", value=f"{char[9]} ({db_manager.get_modifier(char[9]):+})", inline=True)
    embed.add_field(name="❤️ HP", value=f"{char[11]}/{char[10]}", inline=False)
    embed.add_field(name="🛡️ Classe de Armadura", value=str(char[13]), inline=True)
    embed.add_field(name="🏃 Iniciativa", value=f"{char[14]:+}", inline=True)
    embed.add_field(name="👁️ Percepção Passiva", value=str(char[18]), inline=True)
    embed.add_field(name="🔍 Investigação Passiva", value=str(char[19]), inline=True)
    embed.add_field(
        name="🎖️ Nível / Proficiência",
        value=f"Nível {char[12]} · Proficiência {db_manager.get_proficiency_bonus(char[12]):+}",
        inline=False,
    )

    await ctx.send(embed=embed)

@bot.command(name='rola-inicial', aliases=['rolainicial', 'atributos-iniciais'])
async def roll_initial_stats(ctx):
    results = []
    for index in range(1, 8):
        dice = sorted((random.randint(1, 6) for _ in range(4)), reverse=True)
        results.append((sum(dice[:3]), dice))
    lines = [f'**Rolagens de atributos para {ctx.author.display_name}:**']
    for index, (score, dice) in enumerate(results, 1):
        lines.append(f'**{index}. {score}** — dados [{", ".join(map(str, dice))}], descartado {dice[-1]}')
    lines.append('Use os sete totais para preencher FOR, DES, CON, INT, SAB, CAR e o valor restante conforme as regras da sua mesa.')
    await ctx.send('\n'.join(lines))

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
