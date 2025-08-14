import logging
import sys
import random
import os
import pandas as pd
import random
from datetime import date, datetime
from datetime import datetime
from faker import Faker
from airflow.models import Variable
from airflow.hooks.base import BaseHook
import vertica_python

# ✅ Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] [%(filename)s] [%(message)s]',
    handlers=[logging.StreamHandler(sys.stdout)]
)

# ✅ Path to SQL files
SQL_DIR = "/opt/airflow/dags/dag4/sql"
CREATE_SQL_PATH = os.path.join(SQL_DIR, "create.sql")
INSERT_SQL_PATH = os.path.join(SQL_DIR, "insert.sql")

VAR_LAST_ID_KEY = "dag4_last_id"
VERTICA_CONN_ID = "v1"  # ✅ Matches your Airflow connection ID

def load_sql(file_path):
    with open(file_path, "r") as f:
        return f.read()


def fun1():
    fake = Faker('th_TH')
    Faker.seed(42)

    plans = ['Basic', 'Standard', 'Premium', 'Unlimited', 'Baisc', 'Standrd', None]
    devices = ['iPhone 14', 'Samsung Galaxy S23', 'Google Pixel 7', 'Huawei P50', 'Xiaomi 13', 'Nokia3310', '', None]
    issues = ['No signal', 'Slow data', 'Billing error', 'Dropped calls', 'SIM failure', 'None', 'N/A', 'slowdata']
    cities = ['Bangkok', 'Krabi', 'Chiang Mai', 'Phuket', 'Bangk0k', '', None]
    countries = ['Thailand', 'Thailnd', 'TH', None]

    thai_names = [
        'Nattapong Sittichai', 'Siriporn Kittisak', 'Araya Wongchai', 'Supansa Rattanakul',
        'Kanchana Phromma', 'Patcharaporn Meesuk', 'Jintana Boonyawat', 'Ratchanee Saelim',
        'Panida Chaiyasit', 'Anurak Sittichai', 'Pongsakorn Thongchai', 'Kittipong Rattanapong',
        'Somchai Wongsuwan', 'Chatchai Yodkaew', 'Apisit Phanich', 'Thanakorn Suksawat',
        'Prasert Chaiyaphum', 'Suriya Khamdee', 'Thipnapa Suksan', 'Nattaya Chansiri'
    ]

    def generate_thai_phone():
        if random.random() < 0.2:
            return '1234567890'
        number = fake.phone_number()
        digits = ''.join(filter(str.isdigit, number))[-9:]
        return '+66' + digits if len(digits) == 9 else number

    last_id = int(Variable.get(VAR_LAST_ID_KEY, default_var=100))
    new_records = []
    customer_id = last_id

    for i in range(5):
        customer_id = last_id + 1 + i
        record = (
            customer_id,
            random.choice(thai_names) if random.random() > 0.05 else '???',
            generate_thai_phone(),
            fake.email() if random.random() > 0.1 else 'not_an_email',
            random.choice(cities),
            random.choice(countries),
            random.choice(plans),
            random.choice(devices),
            round(random.uniform(0.5, 50.0), 2) if random.random() > 0.2 else None,
            round(random.uniform(10.0, 120.0), 2) if random.random() > 0.2 else None,
            fake.date_between(start_date='-3m', end_date='today') if random.random() > 0.2 else None,
            random.choice(issues),
            random.choice([True, False, 'yes', 'no', None]),
            fake.date_between(
                start_date=datetime.strptime('2025-01-01', '%Y-%m-%d').date(),
                end_date=date.today()
            ) if random.random() > 0.2 else None,
            datetime.now()
        )
        new_records.append(record)

    conn = BaseHook.get_connection(VERTICA_CONN_ID)
    conn_info = {
        'host': conn.host,
        'port': conn.port,
        'user': conn.login,
        'password': conn.password,
        'database': conn.schema,
        'autocommit': False
    }

    create_sql = load_sql(CREATE_SQL_PATH)
    insert_sql = load_sql(INSERT_SQL_PATH)

    conn_v = None
    cursor = None
    try:
        conn_v = vertica_python.connect(**conn_info)
        cursor = conn_v.cursor()

        cursor.execute(create_sql)
        cursor.executemany(insert_sql, new_records)

        conn_v.commit()
        logging.info(f"✅ fun1 inserted {len(new_records)} records into Vertica, IDs {last_id + 1} to {customer_id}")

    except Exception as e:
        if conn_v:
            conn_v.rollback()
        logging.error(f"❌ fun1 error inserting into Vertica: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if conn_v:
            conn_v.close()

    Variable.set(VAR_LAST_ID_KEY, customer_id)

    return {"inserted": len(new_records), "from_id": last_id + 1, "to_id": customer_id}
