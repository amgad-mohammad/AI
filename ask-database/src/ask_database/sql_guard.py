import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError


class UnsafeSQL(Exception):
    """The SQL written by the model is not allowed to run."""


def validate_sql(sql: str, allowed_tables: set[str], max_rows: int) -> str:
    """Return a safe version of the SQL, or raise UnsafeSQL."""
    try:
        statements = [s for s in sqlglot.parse(sql, read="sqlite") if s is not None]
    except SqlglotError as error:
        raise UnsafeSQL(f"cannot understand the SQL: {error}") from error

    if len(statements) != 1:
        raise UnsafeSQL("exactly one statement is allowed")
    tree = statements[0]

    if not isinstance(tree, (exp.Select, exp.Union)):
        raise UnsafeSQL(f"only SELECT is allowed, got {type(tree).__name__}")

    cte_names = {cte.alias.lower() for cte in tree.find_all(exp.CTE)}
    used = {table.name.lower() for table in tree.find_all(exp.Table)} - cte_names
    unknown = used - allowed_tables
    if unknown:
        raise UnsafeSQL(f"tables not allowed: {sorted(unknown)}")

    limit = tree.args.get("limit")
    if limit is None or not _is_small(limit, max_rows):
        tree = tree.limit(max_rows)

    return tree.sql(dialect="sqlite")


def _is_small(limit: exp.Limit, max_rows: int) -> bool:
    value = limit.expression
    return isinstance(value, exp.Literal) and value.is_int and int(value.this) <= max_rows