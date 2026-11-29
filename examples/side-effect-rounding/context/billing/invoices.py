# Repository file outside the diff (unchanged by this MR).
from shop.money import round_cents


def render_line_total(line) -> str:
    return f"{round_cents(line.unit_cents * line.qty) / 100:.2f}"
