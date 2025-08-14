import pandas as pd
from dateutil import parser
from airflow.hooks.base import BaseHook
import vertica_python
import os
from datetime import datetime

def load_sql(file_path):
    with open(file_path, "r") as f:
        return f.read()

def fun5():
    # Step 1: Connect to Vertica
    conn = BaseHook.get_connection("v1")
    conn_info = {
        'host': conn.host,
        'port': conn.port,
        'user': conn.login,
        'password': conn.password,
        'database': conn.schema,
        'autocommit': False
    }

    query = "SELECT * FROM table1"

    with vertica_python.connect(**conn_info) as connection:
        cursor = connection.cursor()
        cursor.execute(query)
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        df = pd.DataFrame(data, columns=columns)

    # Step 2: Normalize column names
    df.columns = [col.strip().lower() for col in df.columns]

    # Step 3: Rename columns
    df = df.rename(columns={
        'customer_id': 'id',
        'phone_number': 'contact',
        'monthly_usage_gb': 'monthly_used_gb',
        'monthly_bill_usd': 'monthly_bill_usd',
        'last_payment_date': 'last_payment_date',
        'support_issue': 'support_issue',
        'is_active': 'is_active'
    })

    # Step 4: Clean fields
    df['id'] = df['id'].fillna('0').astype(str).str.strip()
    df['name'] = df['name'].fillna('name').astype(str).str.strip().str.lower().replace({'???':'no name'})

    df['monthly_used_gb'] = pd.to_numeric(df['monthly_used_gb'].fillna('0').replace(' ', '0'), errors='coerce').fillna(0).astype(int)
    df['monthly_bill_usd'] = pd.to_numeric(df['monthly_bill_usd'].fillna('0').replace([' ', 'error', 'N/A'], '0'), errors='coerce').fillna(0).astype(int)

    df['contact'] = pd.to_numeric(df['contact'].replace('INVALID_PHONE', '66000000000'), errors='coerce').fillna(66000000000).astype(str)

    df['email'] = df['email'].fillna('abc@example.com').replace('not_an_email', 'abc@example.com').astype(str).str.strip().str.lower()
    df['city'] = df['city'].fillna('bangkok').astype(str).str.strip().str.lower().replace({"":'bangkok',None:'bangkok','bangk0k':'bangkok'})

    # cities = ['Bangkok', 'Krabi', 'Chiang Mai', 'Phuket', 'Bangk0k', '', None]
    df['is_active'] = df['is_active'].fillna('no').astype(str).str.strip().str.lower().replace({'true': 'yes', 'false': 'no', '': 'no'})
    
    df['country'] = df['country'].fillna('thailand').astype(str).str.strip().str.lower().replace({'th': 'thailand', 'thailnd': 'thailand'})

    df['plan'] = df['plan'].fillna('standard').astype(str).str.strip().str.lower().replace({'standrd': 'standard', 'baisc': 'basic'})
    df['device'] = df['device'].fillna('nokia1110').astype(str).str.strip().str.lower().replace({'':'nokia1110', None:'nokia1110'}).astype(str).str.strip().str.lower()

    df['last_payment_date'] = pd.to_datetime(df['last_payment_date'].fillna('2000-01-01').replace('unknown', '2000-01-01'), errors='coerce')
    df['support_issue'] = df['support_issue'].fillna('no signal').astype(str).str.strip().str.lower().replace({'':'no signal', None:'no signal', 'n/a':'no signal','none':'no signal',"slowdata":'slow data'})
    df['date'] = pd.to_datetime(df['date'].fillna('2000-01-01').replace('bad_date', '2000-01-01'), errors='coerce')

    # Step 5: Load SQL files
    sql_dir = "/opt/airflow/dags/dag5/sql"
    create_sql = load_sql(os.path.join(sql_dir, "create.sql"))
    insert_sql = load_sql(os.path.join(sql_dir, "insert.sql"))

    # Step 6: Prepare records for insertion
    records = [
        (
            str(row.id),
            str(row.name),
            str(row.contact),
            str(row.email),
            str(row.city),
            str(row.country),
            str(row.plan),
            str(row.device),
            int(row.monthly_used_gb),
            int(row.monthly_bill_usd),
            row.last_payment_date.strftime('%Y-%m-%d') if pd.notnull(row.last_payment_date) else None,
            str(row.support_issue),
            str(row.is_active),
            row.date.strftime('%Y-%m-%d') if pd.notnull(row.date) else None,
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        for row in df.itertuples(index=False)
    ]

    # Step 7: Insert into table2
    with vertica_python.connect(**conn_info) as connection:
        cursor = connection.cursor()
        cursor.execute(create_sql)
        cursor.executemany(insert_sql, records)
        connection.commit()
        print(f"✅ Inserted {len(records)} cleaned records into table2")
