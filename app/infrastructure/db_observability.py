import time
from sqlalchemy import event
from sqlalchemy.engine import Engine
from loguru import logger

@event.listens_for(Engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, execmany):
    context._query_start_time = time.perf_counter()

@event.listens_for(Engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, execmany):
    total_time = time.perf_counter() - context._query_start_time
    # Almacenamos el tiempo en el contexto para que el middleware lo recoja
    context.db_runtime = total_time
    logger.debug(f"SQL Execution Time: {total_time:.4f}s", extra={"db_time": total_time, "query": statement})