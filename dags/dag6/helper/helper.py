import vertica_python
from airflow.hooks.base import BaseHook
from snowflake.connector import connect
import os
from datetime import datetime

SQL_DIR = "/opt/airflow/dags/dag6/sql"

def fun6():
    # ✅ Connect to Snowflake
    sf_conn = BaseHook.get_connection('sf1')
    uri_schema = sf_conn.schema or ''
    if '/' in uri_schema:
        database, schema = uri_schema.split('/', 1)
    else:
        database = sf_conn.extra_dejson.get('database')
        schema = uri_schema or sf_conn.extra_dejson.get('schema') or 'PUBLIC'

    sf = connect(
        user=sf_conn.login,
        password=sf_conn.password,
        account=sf_conn.host,
        warehouse=sf_conn.extra_dejson.get('warehouse'),
        database=database,
        schema=schema,
        role=sf_conn.extra_dejson.get('role')
    )
    sf_cursor = sf.cursor()

    # ✅ Set context
    if database:
        sf_cursor.execute(f'USE DATABASE "{database}"')
    if schema:
        sf_cursor.execute(f'USE SCHEMA "{schema}"')

    # ✅ Create table if needed
    create_sql = open(os.path.join(SQL_DIR, "create.sql")).read()
    sf_cursor.execute(create_sql)

    # ✅ Get latest timestamp
    select_sql = open(os.path.join(SQL_DIR, "select.sql")).read()
    try:
        sf_cursor.execute(select_sql)
        result = sf_cursor.fetchone()
        last_loaded_ts = result[0].strftime('%Y-%m-%d %H:%M:%S') if result and result[0] else '2000-01-01 00:00:00'
    except Exception as e:
        print(f"⚠️ Failed to fetch last_updated: {e}")
        last_loaded_ts = '2000-01-01 00:00:00'

    # ✅ Fetch new records from Vertica
    vertica_conn = BaseHook.get_connection('v1')
    vertica_info = {
        'host': vertica_conn.host,
        'port': vertica_conn.port,
        'user': vertica_conn.login,
        'password': vertica_conn.password,
        'database': vertica_conn.schema,
        'autocommit': False
    }

    vertica_sql_template = open(os.path.join(SQL_DIR, "vertica.sql")).read()
    vertica_sql = vertica_sql_template % last_loaded_ts

    rows = []
    with vertica_python.connect(**vertica_info) as v_conn:
        with v_conn.cursor() as v_cursor:
            v_cursor.execute(vertica_sql)
            rows = v_cursor.fetchall()

    # ✅ Insert into Snowflake using MERGE
    insert_sql = open(os.path.join(SQL_DIR, "insert.sql")).read()
    for row in rows:
        try:
            sf_cursor.execute(insert_sql, tuple(row))
        except Exception as e:
            print(f"❌ Failed to insert row {row[0]}: {e}")

    sf_cursor.close()
    sf.close()

    print(f"✅ Loaded {len(rows)} new rows from Vertica to Snowflake")
