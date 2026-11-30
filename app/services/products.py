from math import ceil

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product, ProductImage
from app.schemas.product import ProductFilter, ProductPage, ProductRead, SortOption, ProductCreate


PAGE_SIZE = 6

QUERY_NAMES = {
    "type": "category",
    "staat": "min_condition",
    "prijs_min": "price_min",
    "prijs_max": "price_max",
    "maat": "size",
    "sort": "sort",
    "pagina": "page",
}

SORT_ORDER = {
    SortOption.NIEUWSTE: (Product.created_at.desc(), Product.id.desc()),
    SortOption.PRIJS_LAAG: (Product.price.asc(), Product.id.desc()),
    SortOption.PRIJS_HOOG: (Product.price.desc(), Product.id.desc()),
    SortOption.STAAT: (Product.condition.desc(), Product.created_at.desc()),
}


def parse_filters(params) -> ProductFilter:
    data = {field: params[name] for name, field in QUERY_NAMES.items() if params.get(name)}
    try:
        return ProductFilter(**data)
    except ValidationError as error:
        invalid = {item["loc"][0] for item in error.errors()}
        return ProductFilter(**{k: v for k, v in data.items() if k not in invalid})


async def list_products(session: AsyncSession, filters: ProductFilter) -> ProductPage:
    query = select(Product).where(Product.is_sold.is_(False))

    if filters.category:
        query = query.where(Product.category == filters.category)
    if filters.min_condition:
        query = query.where(Product.condition >= filters.min_condition)
    if filters.price_min is not None:
        query = query.where(Product.price >= filters.price_min)
    if filters.price_max is not None:
        query = query.where(Product.price <= filters.price_max)
    if filters.size:
        query = query.where(Product.size == filters.size)

    total = await session.scalar(select(func.count()).select_from(query.subquery()))
    pages = max(1, ceil(total / PAGE_SIZE))
    page = min(filters.page, pages)

    result = await session.scalars(
        query.order_by(*SORT_ORDER[filters.sort])
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    )

    return ProductPage(
        items=[ProductRead.model_validate(product) for product in result],
        total=total,
        page=page,
        pages=pages,
        page_size=PAGE_SIZE,
    )

async def create_product(
    session: AsyncSession, data: ProductCreate, image_urls: list[str]
) -> Product:
    product = Product(**data.model_dump())
    product.images = [
        ProductImage(url=url, position=position) for position, url in enumerate(image_urls)
    ]
    session.add(product)
    await session.commit()
    return product


async def list_all_products(session: AsyncSession) -> list[Product]:
    result = await session.scalars(
        select(Product).order_by(Product.created_at.desc(), Product.id.desc())
    )
    return list(result)