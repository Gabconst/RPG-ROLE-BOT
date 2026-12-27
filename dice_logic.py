import random
import re
from typing import Optional, Tuple, Dict, Any

def roll_dice(expression: str, character: Optional[tuple] = None) -> Tuple[Optional[str], Any]:
    """
    Parses and evaluates a dice roll expression (e.g., '1d20+5', '2d6+for') 
    incorporating D&D 5e character attribute modifiers if provided.
    
    Args:
        expression: The dice expression string.
        character: Optional database tuple representing the active character.
        
    Returns:
        A tuple of (rolled_details_string, total_result) or (None, error_message).
    """
    mods: Dict[str, int] = {}
    if character:
        # Fichas atuais incluem id, dono, nome e estado ativo antes dos atributos.
        # Aceita também a tupla legada utilizada por integrações anteriores.
        offset = 2 if len(character) >= 12 else 0
        mods = {
            'for': (character[2 + offset] - 10) // 2,
            'des': (character[3 + offset] - 10) // 2,
            'con': (character[4 + offset] - 10) // 2,
            'int': (character[5 + offset] - 10) // 2,
            'sab': (character[6 + offset] - 10) // 2,
            'car': (character[7 + offset] - 10) // 2,
        }

    # Normalize expression
    expression = expression.lower().replace(' ', '')

    # Replace attributes with their modifiers
    for attr in sorted(mods.keys(), key=len, reverse=True):
        val = mods[attr]
        expression = re.sub(rf'\b{attr}\b', f"{val:+}", expression)

    # Regex to find dice like 2d10 or d20 (treat as 1d20)
    pattern = r'(\d*)d(\d+)'
    
    def replace_dice(match: re.Match) -> str:
        num_str = match.group(1)
        num = int(num_str) if num_str else 1
        sides = int(match.group(2))
        rolls = [random.randint(1, sides) for _ in range(num)]
        if len(rolls) > 1:
            return f"({'+'.join(map(str, rolls))})"
        else:
            return str(rolls[0])

    rolled_expression = re.sub(pattern, replace_dice, expression)
    
    # Security: Check if there are any illegal characters left before evaluation
    if not re.match(r'^[0-9+\-*/().]+$', rolled_expression):
        return None, f"Expressão inválida: {rolled_expression}"

    try:
        # Safe evaluation since expression is strictly validated against numeric/arithmetic whitelist
        total = eval(rolled_expression)
        return rolled_expression, total
    except Exception as e:
        return None, str(e)
