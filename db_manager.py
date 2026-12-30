import os
import sqlite3
from typing import Any, Optional, Tuple

# O Fly.io aponta este caminho para o volume persistente configurado em fly.toml.
DB_PATH = os.getenv('DB_PATH', os.path.join(os.path.dirname(__file__), 'rpg_bot.db'))


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db() -> None:
    """Cria o esquema novo e migra as fichas legadas sem remover dados."""
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    with _connect() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS character_sheets (
                sheet_id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                name TEXT NOT NULL COLLATE NOCASE,
                strength INTEGER NOT NULL DEFAULT 10,
                dexterity INTEGER NOT NULL DEFAULT 10,
                constitution INTEGER NOT NULL DEFAULT 10,
                intelligence INTEGER NOT NULL DEFAULT 10,
                wisdom INTEGER NOT NULL DEFAULT 10,
                charisma INTEGER NOT NULL DEFAULT 10,
                hp_max INTEGER NOT NULL DEFAULT 10,
                hp_current INTEGER NOT NULL DEFAULT 10,
                level INTEGER NOT NULL DEFAULT 1,
                armor_class INTEGER NOT NULL DEFAULT 10,
                initiative INTEGER NOT NULL DEFAULT 0,
                character_class TEXT NOT NULL DEFAULT '',
                subclass TEXT NOT NULL DEFAULT '',
                image_url TEXT NOT NULL DEFAULT '',
                passive_perception INTEGER NOT NULL DEFAULT 10,
                passive_investigation INTEGER NOT NULL DEFAULT 10,
                legacy_user_id INTEGER UNIQUE,
                UNIQUE(owner_id, name)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS active_sheets (
                owner_id INTEGER PRIMARY KEY,
                sheet_id INTEGER NOT NULL,
                FOREIGN KEY(sheet_id) REFERENCES character_sheets(sheet_id) ON DELETE CASCADE
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS sheet_skills (
                skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sheet_id INTEGER NOT NULL,
                name TEXT NOT NULL COLLATE NOCASE,
                bonus INTEGER NOT NULL DEFAULT 0,
                UNIQUE(sheet_id, name),
                FOREIGN KEY(sheet_id) REFERENCES character_sheets(sheet_id) ON DELETE CASCADE
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS sheet_spells (
                spell_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sheet_id INTEGER NOT NULL,
                level INTEGER NOT NULL CHECK(level BETWEEN 0 AND 9),
                name TEXT NOT NULL COLLATE NOCASE,
                damage TEXT NOT NULL DEFAULT '',
                UNIQUE(sheet_id, name),
                FOREIGN KEY(sheet_id) REFERENCES character_sheets(sheet_id) ON DELETE CASCADE
            )
        ''')

        # Compatibilidade com instalações que já tenham criado a tabela sem bônus.
        skill_columns = {row[1] for row in conn.execute('PRAGMA table_info(sheet_skills)')}
        if 'bonus' not in skill_columns:
            conn.execute('ALTER TABLE sheet_skills ADD COLUMN bonus INTEGER NOT NULL DEFAULT 0')

        sheet_columns = {row[1] for row in conn.execute('PRAGMA table_info(character_sheets)')}
        if 'level' not in sheet_columns:
            conn.execute('ALTER TABLE character_sheets ADD COLUMN level INTEGER NOT NULL DEFAULT 1')
        for column, definition in (
            ('armor_class', 'INTEGER NOT NULL DEFAULT 10'),
            ('initiative', 'INTEGER NOT NULL DEFAULT 0'),
            ('character_class', "TEXT NOT NULL DEFAULT ''"),
            ('subclass', "TEXT NOT NULL DEFAULT ''"),
            ('image_url', "TEXT NOT NULL DEFAULT ''"),
            ('passive_perception', 'INTEGER NOT NULL DEFAULT 10'),
            ('passive_investigation', 'INTEGER NOT NULL DEFAULT 10'),
        ):
            if column not in sheet_columns:
                conn.execute(f'ALTER TABLE character_sheets ADD COLUMN {column} {definition}')
        spell_columns = {row[1] for row in conn.execute('PRAGMA table_info(sheet_spells)')}
        if 'damage' not in spell_columns:
            conn.execute("ALTER TABLE sheet_spells ADD COLUMN damage TEXT NOT NULL DEFAULT ''")

        for table in ('sheet_items', 'sheet_talents', 'sheet_abilities'):
            conn.execute(f'''CREATE TABLE IF NOT EXISTS {table} (
                entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sheet_id INTEGER NOT NULL,
                name TEXT NOT NULL COLLATE NOCASE,
                description TEXT NOT NULL DEFAULT '',
                UNIQUE(sheet_id, name),
                FOREIGN KEY(sheet_id) REFERENCES character_sheets(sheet_id) ON DELETE CASCADE
            )''')

        # A tabela antiga continua intacta; legacy_user_id torna a cópia idempotente.
        legacy_exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='characters'"
        ).fetchone()
        if legacy_exists:
            legacy_rows = conn.execute(
                'SELECT user_id, name, strength, dexterity, constitution, intelligence, '
                'wisdom, charisma, hp_max, hp_current FROM characters'
            ).fetchall()
            for row in legacy_rows:
                user_id, old_name, *stats = row
                name = (old_name or 'Personagem').strip() or 'Personagem'
                # Evita colisão com uma ficha criada antes da migração.
                base_name = name[:80]
                candidate = base_name
                suffix = 2
                while conn.execute(
                    'SELECT 1 FROM character_sheets WHERE owner_id = ? AND name = ?',
                    (user_id, candidate),
                ).fetchone():
                    candidate = f'{base_name[:70]} (legada {suffix})'
                    suffix += 1
                cursor = conn.execute(
                    'INSERT OR IGNORE INTO character_sheets '
                    '(owner_id, name, strength, dexterity, constitution, intelligence, '
                    'wisdom, charisma, hp_max, hp_current, legacy_user_id) '
                    'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                    (user_id, candidate, *stats, user_id),
                )
                if cursor.lastrowid:
                    conn.execute(
                        'INSERT OR IGNORE INTO active_sheets (owner_id, sheet_id) VALUES (?, ?)',
                        (user_id, cursor.lastrowid),
                    )


def _owned_sheet(conn: sqlite3.Connection, user_id: int, sheet_id: int):
    return conn.execute(
        'SELECT sheet_id, owner_id, name, strength, dexterity, constitution, intelligence, '
        'wisdom, charisma, hp_max, hp_current FROM character_sheets '
        'WHERE sheet_id = ? AND owner_id = ?',
        (sheet_id, user_id),
    ).fetchone()


def get_character(user_id: int) -> Optional[Tuple[Any, ...]]:
    """Retorna a ficha ativa no formato usado pelo motor de rolagem."""
    with _connect() as conn:
        row = conn.execute(
            'SELECT s.sheet_id, s.owner_id, s.name, 1, s.strength, s.dexterity, s.constitution, '
            's.intelligence, s.wisdom, s.charisma, s.hp_max, s.hp_current, '
            's.level, s.armor_class, s.initiative, s.character_class, s.subclass, s.image_url, '
            's.passive_perception, s.passive_investigation '
            'FROM character_sheets s JOIN active_sheets a ON a.sheet_id = s.sheet_id '
            'WHERE a.owner_id = ?', (user_id,),
        ).fetchone()
        return row


def get_active_character(user_id: int):
    """Formato usado pelos comandos atuais: id, dono, nome, atributos e HP."""
    with _connect() as conn:
        row = conn.execute(
            'SELECT s.sheet_id, s.owner_id, s.name, 1, s.strength, s.dexterity, '
            's.constitution, s.intelligence, s.wisdom, '
            's.charisma, s.hp_max, s.hp_current, s.level '
            ', s.armor_class, s.initiative, s.character_class, s.subclass, s.image_url, '
            's.passive_perception, s.passive_investigation '
            'FROM character_sheets s JOIN active_sheets a ON a.sheet_id = s.sheet_id '
            'WHERE a.owner_id = ?', (user_id,),
        ).fetchone()
    if row is None:
        update_character(user_id, 'strength', 10)
        return get_active_character(user_id)
    return row


def create_character(user_id: int, name: str):
    try:
        result = create_sheet(user_id, name)
    except ValueError as error:
        return False, f'❌ {error}'
    if result is None:
        return False, '❌ Você já possui uma ficha com esse nome.'
    return True, f'✅ Ficha **{name.strip()}** criada e selecionada.'


def list_characters(user_id: int):
    return [(sheet_id, name, bool(active)) for sheet_id, name, _, _, active in list_sheets(user_id)]


def switch_active_character(user_id: int, name: str):
    if set_active_sheet(user_id, name):
        return True, f'✅ Ficha ativa: **{name.strip()}**.'
    return False, '❌ Ficha não encontrada. Use `apk char list` para consultar suas fichas.'


def update_active_character(user_id: int, field: str, value: Any) -> None:
    update_character(user_id, field, value)


def get_skills(sheet_id: int):
    with _connect() as conn:
        return conn.execute(
            'SELECT name, bonus FROM sheet_skills WHERE sheet_id = ? ORDER BY name COLLATE NOCASE',
            (sheet_id,),
        ).fetchall()


def add_skill(sheet_id: int, name: str, bonus: int = 0) -> bool:
    name = name.strip()
    if not name or len(name) > 100:
        raise ValueError('O nome da perícia deve ter entre 1 e 100 caracteres.')
    with _connect() as conn:
        try:
            conn.execute(
                'INSERT INTO sheet_skills (sheet_id, name, bonus) VALUES (?, ?, ?)',
                (sheet_id, name, bonus),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def remove_skill(sheet_id: int, name: str) -> bool:
    with _connect() as conn:
        cursor = conn.execute(
            'DELETE FROM sheet_skills WHERE sheet_id = ? AND name = ?', (sheet_id, name.strip())
        )
        return cursor.rowcount > 0


def update_skill_bonus(sheet_id: int, name: str, bonus: int) -> bool:
    with _connect() as conn:
        cursor = conn.execute(
            'UPDATE sheet_skills SET bonus = ? WHERE sheet_id = ? AND name = ?',
            (bonus, sheet_id, name.strip()),
        )
        return cursor.rowcount > 0


def get_skill(sheet_id: int, name: str):
    with _connect() as conn:
        return conn.execute(
            'SELECT name, bonus FROM sheet_skills WHERE sheet_id = ? AND name = ?',
            (sheet_id, name.strip()),
        ).fetchone()


def rename_skill(sheet_id: int, old_name: str, new_name: str) -> bool:
    new_name = new_name.strip()
    if not new_name or len(new_name) > 100:
        raise ValueError('O nome da perícia deve ter entre 1 e 100 caracteres.')
    with _connect() as conn:
        try:
            cursor = conn.execute(
                'UPDATE sheet_skills SET name = ? WHERE sheet_id = ? AND name = ?',
                (new_name, sheet_id, old_name.strip()),
            )
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            return False


def get_spells(sheet_id: int):
    with _connect() as conn:
        return conn.execute(
            'SELECT level, name, damage FROM sheet_spells WHERE sheet_id = ? '
            'ORDER BY level, name COLLATE NOCASE', (sheet_id,),
        ).fetchall()


def add_spell(sheet_id: int, level: int, name: str, damage: str = '') -> bool:
    name = name.strip()
    if not 0 <= level <= 9:
        raise ValueError('O nível da magia deve estar entre 0 e 9.')
    if not name or len(name) > 100:
        raise ValueError('O nome da magia deve ter entre 1 e 100 caracteres.')
    with _connect() as conn:
        try:
            conn.execute(
                'INSERT INTO sheet_spells (sheet_id, level, name, damage) VALUES (?, ?, ?, ?)',
                (sheet_id, level, name, damage.strip()),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def get_spell(sheet_id: int, name: str):
    with _connect() as conn:
        return conn.execute(
            'SELECT level, name, damage FROM sheet_spells WHERE sheet_id = ? AND name = ?',
            (sheet_id, name.strip()),
        ).fetchone()


def set_spell_damage(sheet_id: int, name: str, damage: str) -> bool:
    with _connect() as conn:
        cursor = conn.execute(
            'UPDATE sheet_spells SET damage = ? WHERE sheet_id = ? AND name = ?',
            (damage.strip(), sheet_id, name.strip()),
        )
        return cursor.rowcount > 0


_COLLECTION_TABLES = {
    'item': 'sheet_items',
    'talent': 'sheet_talents',
    'ability': 'sheet_abilities',
}


def get_entries(sheet_id: int, collection: str):
    table = _COLLECTION_TABLES[collection]
    with _connect() as conn:
        return conn.execute(
            f'SELECT name, description FROM {table} WHERE sheet_id = ? ORDER BY name COLLATE NOCASE',
            (sheet_id,),
        ).fetchall()


def add_entry(sheet_id: int, collection: str, name: str, description: str = '') -> bool:
    table = _COLLECTION_TABLES[collection]
    name, description = name.strip(), description.strip()
    if not name or len(name) > 100:
        raise ValueError('O nome deve ter entre 1 e 100 caracteres.')
    if len(description) > 4000:
        raise ValueError('A descrição pode ter até 4.000 caracteres.')
    with _connect() as conn:
        try:
            conn.execute(
                f'INSERT INTO {table} (sheet_id, name, description) VALUES (?, ?, ?)',
                (sheet_id, name, description),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def remove_entry(sheet_id: int, collection: str, name: str) -> bool:
    table = _COLLECTION_TABLES[collection]
    with _connect() as conn:
        cursor = conn.execute(
            f'DELETE FROM {table} WHERE sheet_id = ? AND name = ?',
            (sheet_id, name.strip()),
        )
        return cursor.rowcount > 0


def update_entry(sheet_id: int, collection: str, name: str, description: str) -> bool:
    table = _COLLECTION_TABLES[collection]
    description = description.strip()
    if len(description) > 4000:
        raise ValueError('A descrição pode ter até 4.000 caracteres.')
    with _connect() as conn:
        cursor = conn.execute(
            f'UPDATE {table} SET description = ? WHERE sheet_id = ? AND name = ?',
            (description, sheet_id, name.strip()),
        )
        return cursor.rowcount > 0


def remove_spell(sheet_id: int, level: int, name: str) -> bool:
    with _connect() as conn:
        cursor = conn.execute(
            'DELETE FROM sheet_spells WHERE sheet_id = ? AND level = ? AND name = ?',
            (sheet_id, level, name.strip()),
        )
        return cursor.rowcount > 0


def rename_spell(sheet_id: int, old_name: str, new_name: str, level: Optional[int] = None) -> bool:
    new_name = new_name.strip()
    if not new_name or len(new_name) > 100:
        raise ValueError('O nome da magia deve ter entre 1 e 100 caracteres.')
    with _connect() as conn:
        try:
            if level is None:
                cursor = conn.execute(
                    'UPDATE sheet_spells SET name = ? WHERE sheet_id = ? AND name = ?',
                    (new_name, sheet_id, old_name.strip()),
                )
            else:
                cursor = conn.execute(
                    'UPDATE sheet_spells SET name = ? WHERE sheet_id = ? AND level = ? AND name = ?',
                    (new_name, sheet_id, level, old_name.strip()),
                )
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            return False


def move_spell(sheet_id: int, old_level: int, new_level: int, name: str) -> bool:
    if not 0 <= new_level <= 9:
        raise ValueError('O nível da magia deve estar entre 0 e 9.')
    with _connect() as conn:
        try:
            cursor = conn.execute(
                'UPDATE sheet_spells SET level = ? WHERE sheet_id = ? AND level = ? AND name = ?',
                (new_level, sheet_id, old_level, name.strip()),
            )
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            return False


def update_character(user_id: int, field: str, value: Any) -> None:
    """Atualiza um campo permitido na ficha ativa, criando-a se necessário."""
    allowed = {'strength', 'dexterity', 'constitution', 'intelligence', 'wisdom',
               'charisma', 'hp_max', 'hp_current', 'level', 'armor_class',
               'initiative', 'character_class', 'subclass', 'image_url',
               'passive_perception', 'passive_investigation'}
    if field not in allowed:
        raise ValueError('Campo de ficha inválido.')
    with _connect() as conn:
        active = conn.execute(
            'SELECT sheet_id FROM active_sheets WHERE owner_id = ?', (user_id,)
        ).fetchone()
        if active is None:
            existing = conn.execute(
                'SELECT sheet_id FROM character_sheets WHERE owner_id = ? ORDER BY sheet_id LIMIT 1',
                (user_id,),
            ).fetchone()
            if existing:
                sheet_id = existing[0]
            else:
                cursor = conn.execute(
                    'INSERT INTO character_sheets (owner_id, name) VALUES (?, ?)',
                    (user_id, 'Personagem'),
                )
                sheet_id = cursor.lastrowid
            conn.execute(
                'INSERT INTO active_sheets (owner_id, sheet_id) VALUES (?, ?)',
                (user_id, sheet_id),
            )
        else:
            sheet_id = active[0]
        conn.execute(
            f'UPDATE character_sheets SET {field} = ? WHERE sheet_id = ?', (value, sheet_id)
        )


def create_sheet(user_id: int, name: str) -> Optional[int]:
    name = name.strip()
    if not name or len(name) > 80:
        raise ValueError('O nome deve ter entre 1 e 80 caracteres.')
    with _connect() as conn:
        try:
            cursor = conn.execute(
                'INSERT INTO character_sheets (owner_id, name) VALUES (?, ?)', (user_id, name)
            )
            sheet_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        conn.execute(
            'INSERT INTO active_sheets (owner_id, sheet_id) VALUES (?, ?) '
            'ON CONFLICT(owner_id) DO UPDATE SET sheet_id = excluded.sheet_id',
            (user_id, sheet_id),
        )
        return sheet_id


def list_sheets(user_id: int):
    with _connect() as conn:
        return conn.execute(
            'SELECT s.sheet_id, s.name, s.hp_current, s.hp_max, '
            'CASE WHEN a.sheet_id = s.sheet_id THEN 1 ELSE 0 END '
            'FROM character_sheets s LEFT JOIN active_sheets a ON a.owner_id = s.owner_id '
            'WHERE s.owner_id = ? ORDER BY s.sheet_id', (user_id,),
        ).fetchall()


def get_sheet(user_id: int, name: str):
    with _connect() as conn:
        return conn.execute(
            'SELECT s.sheet_id, s.owner_id, s.name, s.strength, s.dexterity, s.constitution, '
            's.intelligence, s.wisdom, s.charisma, s.hp_max, s.hp_current '
            'FROM character_sheets s WHERE s.owner_id = ? AND s.name = ?',
            (user_id, name.strip()),
        ).fetchone()


def set_active_sheet(user_id: int, name: str) -> bool:
    with _connect() as conn:
        row = conn.execute(
            'SELECT sheet_id FROM character_sheets WHERE owner_id = ? AND name = ?',
            (user_id, name.strip()),
        ).fetchone()
        if not row:
            return False
        conn.execute(
            'INSERT INTO active_sheets (owner_id, sheet_id) VALUES (?, ?) '
            'ON CONFLICT(owner_id) DO UPDATE SET sheet_id = excluded.sheet_id',
            (user_id, row[0]),
        )
        return True


def rename_sheet(user_id: int, old_name: str, new_name: str) -> bool:
    new_name = new_name.strip()
    if not new_name or len(new_name) > 80:
        raise ValueError('O nome deve ter entre 1 e 80 caracteres.')
    with _connect() as conn:
        try:
            cursor = conn.execute(
                'UPDATE character_sheets SET name = ? WHERE owner_id = ? AND name = ?',
                (new_name, user_id, old_name.strip()),
            )
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            return False


def delete_sheet(user_id: int, name: str) -> bool:
    with _connect() as conn:
        row = conn.execute(
            'SELECT sheet_id FROM character_sheets WHERE owner_id = ? AND name = ?',
            (user_id, name.strip()),
        ).fetchone()
        if not row:
            return False
        active = conn.execute(
            'SELECT sheet_id FROM active_sheets WHERE owner_id = ?', (user_id,)
        ).fetchone()
        conn.execute('DELETE FROM character_sheets WHERE sheet_id = ?', (row[0],))
        if active and active[0] == row[0]:
            remaining = conn.execute(
                'SELECT sheet_id FROM character_sheets WHERE owner_id = ? ORDER BY sheet_id LIMIT 1',
                (user_id,),
            ).fetchone()
            if remaining:
                conn.execute(
                    'INSERT INTO active_sheets (owner_id, sheet_id) VALUES (?, ?) '
                    'ON CONFLICT(owner_id) DO UPDATE SET sheet_id = excluded.sheet_id',
                    (user_id, remaining[0]),
                )
            else:
                conn.execute('DELETE FROM active_sheets WHERE owner_id = ?', (user_id,))
        return True


def get_modifier(value: int) -> int:
    """Calcula o modificador de atributo de D&D 5e."""
    return (value - 10) // 2


def get_proficiency_bonus(level: int) -> int:
    """Retorna o bônus de proficiência de D&D 5e para níveis de 1 a 20."""
    if not 1 <= level <= 20:
        raise ValueError('O nível deve estar entre 1 e 20.')
    return min(6, 2 + (level - 1) // 4)
