from typing import Any, List, Optional

from fastmcp import FastMCP
from pydantic import BaseModel, Field

from db import get_db

mcp = FastMCP("Catalog")


class Product(BaseModel):
    """Product information"""

    product_id: int
    product_name: str
    category: str
    price: float
    in_stock: bool
    description: str


class Page(BaseModel):
    """A page of results from a search query."""

    products: List[Product] = Field(
        description="The list of results on the current page."
    )
    page: int = Field(description="The current page number.")
    total: int = Field(description="The total number of results.")
    limit: int = Field(description="The number of results per page.")


@mcp.tool
def search_products(
    term: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    page: int = 1,
    limit: int = 20,
) -> Page:
    """Queries the product catalog with search criteria and pagination.

    Args:
        term: A search term for case-insensitive matching in product name and description.
        category: The category name to filter by.
        min_price: The minimum price for the product.
        max_price: The maximum price for the product.
        page: The page number for pagination.
        limit: The number of results per page.

    Returns:
        A Page object containing the query results and pagination details.
    """
    db = get_db()
    params: list[Any] = []

    count_query = "SELECT COUNT(*) FROM products WHERE in_stock = TRUE"
    query = "SELECT * FROM products WHERE in_stock = TRUE"

    if term:
        condition = " AND (lower(product_name) LIKE ? OR lower(description) LIKE ?)"
        query += condition
        count_query += condition
        params.extend([f"%{term.lower()}%"] * 2)

    if category:
        condition = " AND lower(category) = ?"
        query += condition
        count_query += condition
        params.append(category.lower())

    if min_price is not None:
        condition = " AND price >= ?"
        query += condition
        count_query += condition
        params.append(min_price)

    if max_price is not None:
        condition = " AND price <= ?"
        query += condition
        count_query += condition
        params.append(max_price)

    total_row = db.execute(count_query, params).fetchone()
    total = total_row[0] if total_row else 0

    query += f" LIMIT {limit} OFFSET {(page - 1) * limit}"

    cursor = db.execute(query, params)
    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()
    products = [Product(**dict(zip(columns, row))) for row in rows]

    return Page(products=products, page=page, total=total, limit=limit)


@mcp.tool
def get_product_details(product_id: int) -> Optional[Product]:
    """Gets the details of a specific product by its ID.

    Args:
        product_id: The ID of the product to retrieve.

    Returns:
        A dictionary representing the product details, or None if not found.
    """
    db = get_db()
    cursor = db.execute("SELECT * FROM products WHERE product_id = ?", [product_id])

    columns = [desc[0] for desc in cursor.description]
    row = cursor.fetchone()

    return Product(**dict(zip(columns, row))) if row else None


if __name__ == "__main__":
    mcp.run()
