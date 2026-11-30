from decimal import Decimal
from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.models.enums import Category, Size

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(directory=BASE_DIR / "templates")

CATEGORY_LABELS = {
    Category.ACCESSOIRES: "Accessoires",
    Category.JASSEN: "Jassen",
    Category.OVERHEMDEN: "Overhemden",
    Category.JEANS: "Jeans",
    Category.SCHOENEN: "Schoenen",
    Category.SWEATERS: "Sweaters",
    Category.T_SHIRTS: "T-shirts",
    Category.SETS: "Sets",
}

CONDITION_LABELS = {
    5: "5/5 · Als nieuw",
    4: "4/5 · Zeer goed",
    3: "3/5 · Goed",
    2: "2/5 · Redelijk",
    1: "1/5 · Met gebreken",
}


def format_euro(value: Decimal) -> str:
    if value == value.to_integral_value():
        return f"€ {int(value)}"
    return f"€ {value:.2f}".replace(".", ",")


templates.env.filters["euro"] = format_euro
templates.env.globals.update(
    category_labels=CATEGORY_LABELS,
    condition_labels=CONDITION_LABELS,
    size_labels={size: size.value for size in Size},
)