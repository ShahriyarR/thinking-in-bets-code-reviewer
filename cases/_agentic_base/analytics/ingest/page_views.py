from analytics import warehouse


def ingest(batch: list) -> None:
    warehouse.insert("page_views", [{"path": e["path"], "ts": e["ts"]} for e in batch])
