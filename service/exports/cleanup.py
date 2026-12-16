import psycopg

from . import config


def delete_old_exports(conn, days=30, batch=1000):
    if days < 1 or batch < 1:
        raise ValueError("days and batch must be at least 1")
    while True:
        with conn.transaction():
            conn.execute("SET LOCAL statement_timeout = '30s'")
            cur = conn.execute(
                "DELETE FROM exports WHERE id IN ("
                " SELECT id FROM exports WHERE status = 'done' AND finished_at < now() - make_interval(days => %s)"
                " LIMIT %s)",
                (days, batch),
            )
        if cur.rowcount < batch:
            return


def main():
    with psycopg.connect(config.DATABASE_URL) as conn:
        delete_old_exports(conn)


if __name__ == "__main__":
    main()
