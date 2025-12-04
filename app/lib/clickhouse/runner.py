from typing import Any, Dict, Sequence


def run_query(ch, sql: str, parameters: Dict[str, Any]) -> Sequence[tuple]:
    return ch.query(sql, parameters=parameters).result_rows
