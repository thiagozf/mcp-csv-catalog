from functools import cache
import duckdb


@cache
def get_db():
    """Connects to a DuckDB database and loads the product catalog from a CSV file.

    The database connection is cached to ensure that the CSV file is only read once.
    A table named 'products' is created in the database.

    Returns:
        duckdb.DuckDBPyConnection: A connection to the DuckDB database.
    """
    con = duckdb.connect(database=":memory:", read_only=False)
    con.execute("""
        CREATE TABLE products (
            product_id INTEGER,
            product_name VARCHAR,
            category VARCHAR,
            price DECIMAL(10, 2),
            in_stock BOOLEAN,
            description VARCHAR
        );
    """)
    con.execute("COPY products FROM 'data.csv' (DELIMITER ',', HEADER true);")
    return con
