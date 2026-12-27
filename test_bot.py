import os

# Use a temporary DB for tests
os.environ['DB_PATH'] = 'test_rpg.db'

import db_manager
import dice_logic

def test_db_multi_char():
    print("Testando Múltiplas Fichas...")
    db_manager.init_db()
    user_id = 999

    # Create first char
    success, msg = db_manager.create_character(user_id, "Personagem A")
    assert success
    char_a = db_manager.get_active_character(user_id)
    assert char_a[2] == "Personagem A"
    assert char_a[3] == 1 # is_active

    # Create second char
    success, msg = db_manager.create_character(user_id, "Personagem B")
    assert success
    # Check switch
    success, msg = db_manager.switch_active_character(user_id, "Personagem B")
    assert success
    char_b = db_manager.get_active_character(user_id)
    assert char_b[2] == "Personagem B"
    assert char_b[3] == 1

    print("✅ Múltiplas Fichas OK!")

def test_skills_spells():
    print("Testando Perícias e Magias...")
    user_id = 999
    char = db_manager.get_active_character(user_id)
    char_id = char[0]

    # Skills
    db_manager.add_skill(char_id, "Atletismo", 5)
    skills = db_manager.get_skills(char_id)
    assert len(skills) == 1
    assert skills[0][0] == "Atletismo"
    assert skills[0][1] == 5

    # Spells
    db_manager.add_spell(char_id, 1, "Mísseis Mágicos")
    spells = db_manager.get_spells(char_id)
    assert len(spells) == 1
    assert spells[0][0] == 1
    assert spells[0][1] == "Mísseis Mágicos"

    print("✅ Perícias e Magias OK!")

def test_dice_with_active_char():
    print("Testando Lógica de Dados com Ficha Ativa...")
    user_id = 999
    db_manager.update_active_character(user_id, 'strength', 18) # +4 modifier
    char = db_manager.get_active_character(user_id)

    rolled, total = dice_logic.roll_dice("1d1+for", char)
    assert total == 5
    print("✅ Lógica de Dados OK!")

if __name__ == '__main__':
    try:
        test_db_multi_char()
        test_skills_spells()
        test_dice_with_active_char()
        print("\n🎉 Todos os testes passaram!")
    finally:
        if os.path.exists('test_rpg.db'):
            os.remove('test_rpg.db')
