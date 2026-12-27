import ast
import math
import operator
from datetime import date

from fastmcp import FastMCP


mcp = FastMCP("Calculation Tools Server")

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_MAX_EXPRESSION_LENGTH = 256
_MAX_POWER = 100
_MAX_MAGNITUDE = 1e100

_UNIT_ALIASES = {
    "c": "c",
    "celsius": "c",
    "°c": "c",
    "f": "f",
    "fahrenheit": "f",
    "°f": "f",
    "k": "k",
    "kelvin": "k",
    "mm": "mm",
    "millimeter": "mm",
    "millimeters": "mm",
    "cm": "cm",
    "centimeter": "cm",
    "centimeters": "cm",
    "m": "m",
    "meter": "m",
    "meters": "m",
    "km": "km",
    "kilometer": "km",
    "kilometers": "km",
    "in": "in",
    "inch": "in",
    "inches": "in",
    "ft": "ft",
    "foot": "ft",
    "feet": "ft",
    "mi": "mi",
    "mile": "mi",
    "miles": "mi",
    "mg": "mg",
    "milligram": "mg",
    "milligrams": "mg",
    "g": "g",
    "gram": "g",
    "grams": "g",
    "kg": "kg",
    "kilogram": "kg",
    "kilograms": "kg",
    "lb": "lb",
    "lbs": "lb",
    "pound": "lb",
    "pounds": "lb",
    "oz": "oz",
    "ounce": "oz",
    "ounces": "oz",
}
_UNIT_GROUPS = {
    "length": {
        "mm": 0.001,
        "cm": 0.01,
        "m": 1.0,
        "km": 1000.0,
        "in": 0.0254,
        "ft": 0.3048,
        "mi": 1609.344,
    },
    "mass": {
        "mg": 0.000001,
        "g": 0.001,
        "kg": 1.0,
        "lb": 0.45359237,
        "oz": 0.028349523125,
    },
}


def _evaluate(node: ast.AST) -> int | float:
    if isinstance(node, ast.Expression):
        result = _evaluate(node.body)
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric literals are allowed.")
        result = node.value
    elif isinstance(node, ast.BinOp):
        operator_function = _BINARY_OPERATORS.get(type(node.op))
        if operator_function is None:
            raise ValueError("This arithmetic operator is not supported.")

        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > _MAX_POWER:
            raise ValueError(f"Exponents must be between {-_MAX_POWER} and {_MAX_POWER}.")
        try:
            result = operator_function(left, right)
        except ZeroDivisionError as error:
            raise ValueError("Division by zero is not allowed.") from error
        except OverflowError as error:
            raise ValueError("The calculation result is too large.") from error
    elif isinstance(node, ast.UnaryOp):
        operator_function = _UNARY_OPERATORS.get(type(node.op))
        if operator_function is None:
            raise ValueError("This unary operator is not supported.")
        result = operator_function(_evaluate(node.operand))
    else:
        raise ValueError("Only numeric arithmetic expressions are allowed.")

    if isinstance(result, complex):
        raise ValueError("Complex results are not supported.")
    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("The calculation result must be finite.")
    if abs(result) > _MAX_MAGNITUDE:
        raise ValueError("The calculation result is too large.")
    return result


@mcp.tool()
def calculate(expression: str) -> dict:
    """Safely evaluate a basic arithmetic expression.

    Supports numbers, parentheses, +, -, *, /, //, %, and powers (**).
    Function calls, variables, and other Python expressions are rejected.

    Args:
        expression: Arithmetic expression to evaluate.
    """
    if not expression.strip():
        raise ValueError("The expression cannot be empty.")
    if len(expression) > _MAX_EXPRESSION_LENGTH:
        raise ValueError("The expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as error:
        raise ValueError("Enter a valid arithmetic expression.") from error

    return {"expression": expression, "result": _evaluate(tree)}


@mcp.tool()
def convert_units(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert between temperature, length, and mass units.

    Supported units include C/F/K, mm/cm/m/km/in/ft/mi, and
    mg/g/kg/lb/oz. Unit names and common plural forms are accepted.

    Args:
        value: Numeric value to convert.
        from_unit: Unit of the input value.
        to_unit: Unit to convert the value into.
    """
    if not math.isfinite(value):
        raise ValueError("The value must be finite.")

    source = _UNIT_ALIASES.get(from_unit.strip().lower())
    target = _UNIT_ALIASES.get(to_unit.strip().lower())
    if source is None or target is None:
        raise ValueError("One or both units are unsupported.")

    temperature_units = {"c", "f", "k"}
    if source in temperature_units or target in temperature_units:
        if source not in temperature_units or target not in temperature_units:
            raise ValueError("Temperature cannot be converted to length or mass.")

        minimums = {"c": -273.15, "f": -459.67, "k": 0.0}
        if value < minimums[source]:
            raise ValueError("Temperature is below absolute zero.")

        celsius = {
            "c": value,
            "f": (value - 32) * 5 / 9,
            "k": value - 273.15,
        }[source]
        converted = {
            "c": celsius,
            "f": celsius * 9 / 5 + 32,
            "k": celsius + 273.15,
        }[target]
    else:
        source_group = next(
            (group for group, units in _UNIT_GROUPS.items() if source in units),
            None,
        )
        target_group = next(
            (group for group, units in _UNIT_GROUPS.items() if target in units),
            None,
        )
        if source_group is None or source_group != target_group:
            raise ValueError("Units must belong to the same supported category.")
        units = _UNIT_GROUPS[source_group]
        converted = value * units[source] / units[target]

    return {
        "value": value,
        "from_unit": source,
        "converted_value": round(converted, 10),
        "to_unit": target,
    }


@mcp.tool()
def calculate_date_difference(start_date: str, end_date: str) -> dict:
    """Calculate the signed number of calendar days between two ISO dates.

    The result is end_date minus start_date, so it is negative when the end
    date comes before the start date.

    Args:
        start_date: Start date in YYYY-MM-DD format.
        end_date: End date in YYYY-MM-DD format.
    """
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError as error:
        raise ValueError("Dates must be valid and use YYYY-MM-DD format.") from error

    return {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "days_between": (end - start).days,
    }


if __name__ == "__main__":
    mcp.run(show_banner=False)
