import ast
import operator
import random
import re
from typing import Any, Dict, Optional, Tuple

MAX_DICE_PER_EXPRESSION = 10_000
MAX_DIE_SIDES = 1_000_000_000
MAX_EXPRESSION_LENGTH = 500

_TOKEN = re.compile(
    r'\s*(?:(?P<dice>(?P<count>\d*)d(?P<sides>\d+))|'
    r'(?P<name>[a-z._]+)|(?P<number>\d+)|(?P<operator>[+\-*/()]))',
    re.IGNORECASE,
)

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _safe_calculate(expression: str) -> Any:
    """Avalia somente aritmética numérica simples, sem chamar eval()."""
    try:
        tree = ast.parse(expression, mode='eval')
    except (SyntaxError, ValueError):
        raise ValueError('Expressão matemática inválida.')

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            left = visit(node.left)
            right = visit(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ValueError('Não é possível dividir por zero.')
            return _BINARY_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
            return _UNARY_OPERATORS[type(node.op)](visit(node.operand))
        raise ValueError('Expressão matemática inválida.')

    return visit(tree)


def _character_modifiers(character: Optional[tuple]) -> Dict[str, int]:
    if not character:
        return {}
    # Ficha atual: id, dono, nome, ativa, atributos..., HP..., nível.
    # Também aceita a tupla legada usada por integrações e exemplos anteriores.
    offset = 2 if len(character) >= 12 else 0
    return {
        'for': (character[2 + offset] - 10) // 2,
        'des': (character[3 + offset] - 10) // 2,
        'con': (character[4 + offset] - 10) // 2,
        'int': (character[5 + offset] - 10) // 2,
        'sab': (character[6 + offset] - 10) // 2,
        'car': (character[7 + offset] - 10) // 2,
    }


def roll_dice(
    expression: str,
    character: Optional[tuple] = None,
    advantage: bool = False,
) -> Tuple[Optional[str], Any]:
    """Rola uma expressão de dados e retorna um resumo e o total.

    Aceita dados de qualquer quantidade e lado, bônus numéricos, atributos,
    proficiência, parênteses e operações aritméticas básicas. O limite de
    segurança é de 10.000 dados por expressão.
    """
    expression = expression.lower().replace(' ', '')
    if not expression:
        return None, 'Digite uma expressão de dados.'
    if len(expression) > MAX_EXPRESSION_LENGTH:
        return None, f'A expressão pode ter até {MAX_EXPRESSION_LENGTH} caracteres.'

    mods = _character_modifiers(character)
    if character and len(character) >= 13:
        level = character[12]
    else:
        level = 1
    proficiency = min(6, 2 + (max(1, min(20, level)) - 1) // 4)

    calculated: list[str] = []
    dice_details = []
    bonus_details = []
    dice_count = 0
    d20_terms = 0
    position = 0

    try:
        while position < len(expression):
            match = _TOKEN.match(expression, position)
            if not match:
                return None, f'Expressão inválida perto de: {expression[position:position + 20]}'
            position = match.end()

            if match.group('dice'):
                count = int(match.group('count') or 1)
                sides = int(match.group('sides'))
                if count < 1:
                    return None, 'A quantidade de dados precisa ser maior que zero.'
                if sides < 1 or sides > MAX_DIE_SIDES:
                    return None, f'Cada dado precisa ter entre 1 e {MAX_DIE_SIDES} lados.'
                dice_count += count
                if dice_count > MAX_DICE_PER_EXPRESSION:
                    return None, f'O limite é de {MAX_DICE_PER_EXPRESSION} dados por rolagem.'

                # A forma 2d20 também é tratada como vantagem, conforme o atalho
                # solicitado; d20+d20 continua disponível para somar dois testes.
                is_advantage_die = sides == 20 and (
                    advantage or (not advantage and count == 2)
                )
                if is_advantage_die:
                    d20_terms += 1
                    if count not in (1, 2):
                        return None, 'Com vantagem, use `d20` ou `2d20` como o dado de vinte lados.'
                    rolls = [random.randint(1, 20) for _ in range(2)]
                    value = max(rolls)
                    dice_details.append(
                        f'd20 com vantagem: resultados [{rolls[0]}, {rolls[1]}] '
                        f'(mantido {value})'
                    )
                else:
                    rolls = [random.randint(1, sides) for _ in range(count)]
                    value = sum(rolls)
                    if count == 1:
                        dice_details.append(f'd{sides}: resultado [{rolls[0]}]')
                    else:
                        dice_details.append(
                            f'{count}d{sides}: resultados [{", ".join(map(str, rolls))}] '
                            f'(soma {value})'
                        )
                calculated.append(str(value))
                continue

            if match.group('name'):
                name = match.group('name').lower()
                if name in mods:
                    value = mods[name]
                    bonus_details.append(f'{name.upper()} {value:+}')
                elif name == 'prof':
                    value = proficiency
                    bonus_details.append(f'PROF {value:+}')
                elif name == 'percep.pass' and character and len(character) >= 20:
                    value = character[18]
                    bonus_details.append(f'PERCEP.PASS {value}')
                elif name == 'investigacao.pass' and character and len(character) >= 20:
                    value = character[19]
                    bonus_details.append(f'INVESTIGACAO.PASS {value}')
                else:
                    return None, f'Bônus desconhecido: {name}.'
                calculated.append(str(value))
                continue

            if match.group('number'):
                value = int(match.group('number'))
                bonus_details.append(f'{value:+}')
                calculated.append(str(value))
                continue

            calculated.append(match.group('operator'))

        if advantage and d20_terms != 1:
            return None, 'Vantagem exige exatamente um termo de d20, por exemplo `apk adv d20+for`.'

        total = _safe_calculate(''.join(calculated))
        detail_sections = []
        if dice_details:
            detail_sections.append('**Dados rolados:**\n' + '\n'.join(f'• {item}' for item in dice_details))
        if bonus_details:
            detail_sections.append('**Bônus:** ' + ', '.join(bonus_details))
        details = '\n'.join(detail_sections) or 'Sem dados ou bônus adicionais.'
        return details, total
    except (OverflowError, ValueError, ZeroDivisionError) as error:
        return None, str(error)
