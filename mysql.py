# d:\code\test\mysql_migrate.py
import argparse
import logging
import re

def is_valid_identifier(name):
    return re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name) is not None

def get_conn(host, port, user, password, database):
    import pymysql
    return pymysql.connect(host=host, port=port, user=user, password=password, database=database, charset="utf8mb4", autocommit=False)

def get_columns(conn, table):
    with conn.cursor() as cur:
        cur.execute(f"SHOW COLUMNS FROM `{table}`")
        return [row[0] for row in cur.fetchall()]

def count_ids(conn, id_table):
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(1) FROM `{id_table}`")
        return cur.fetchone()[0]

def fetch_batch_ids(conn, id_table, limit):
    with conn.cursor() as cur:
        cur.execute(f"SELECT id FROM `{id_table}` LIMIT %s FOR UPDATE", (limit,))
        rows = cur.fetchall()
        return [r[0] for r in rows]

def migrate_batch(conn, source_table, target_table, id_table, ids, cols):
    placeholders = ",".join(["%s"] * len(ids))
    cols_list = ",".join([f"`{c}`" for c in cols])
    with conn.cursor() as cur:
        cur.execute(
            f"INSERT INTO `{target_table}` ({cols_list}) "
            f"SELECT {cols_list} FROM `{source_table}` WHERE id IN ({placeholders})",
            ids
        )
        cur.execute(
            f"DELETE FROM `{id_table}` WHERE id IN ({placeholders})",
            ids
        )

def migrate(host, port, user, password, database, source_table, target_table, id_table, batch_size):
    if not is_valid_identifier(source_table) or not is_valid_identifier(target_table) or not is_valid_identifier(id_table):
        raise ValueError("表名仅支持字母、数字、下划线，且不能以数字开头")
    conn = get_conn(host, port, user, password, database)
    try:
        source_cols = get_columns(conn, source_table)
        target_cols = get_columns(conn, target_table)
        if "id" not in source_cols or "id" not in target_cols:
            raise RuntimeError("源/目标表必须包含 id")
        if source_cols != target_cols:
            raise RuntimeError("源表与目标表的列必须一致且顺序相同")
        total = count_ids(conn, id_table)
        logging.info("总计待迁移ID: %d", total)
        moved = 0
        while True:
            ids = fetch_batch_ids(conn, id_table, batch_size)
            if not ids:
                break
            try:
                migrate_batch(conn, source_table, target_table, id_table, ids, source_cols)
                conn.commit()
                moved += len(ids)
                logging.info("已迁移: %d/%d", moved, total)
            except Exception as e:
                conn.rollback()
                raise e
        remaining = count_ids(conn, id_table)
        logging.info("剩余未迁移ID: %d", remaining)
    finally:
        conn.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--database", required=True)
    parser.add_argument("--source-table", default="t_shop_dishes")
    parser.add_argument("--target-table", default="t_shop_dishes_new")
    parser.add_argument("--id-table", default="t_shop_dishes_id")
    parser.add_argument("--batch-size", type=int, default=10)
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO), format="%(asctime)s %(levelname)s %(message)s")
    migrate(args.host, args.port, args.user, args.password, args.database, args.source_table, args.target_table, args.id_table, args.batch_size)

if __name__ == "__main__":
    main()