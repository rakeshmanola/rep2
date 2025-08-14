from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from datetime import datetime
from dag4.helper.helper import fun1

with DAG(
    dag_id='dag4',
    schedule_interval='*/1 * * * *',  # every minute
    catchup=False,                    # don't backfill old runs
    start_date=datetime(2021, 1, 1),  # start date in the past
    tags=['auto']                     # optional: helps organize DAGs
) as dag:
    start = EmptyOperator(task_id='start')
    task4 = PythonOperator(task_id='task4', python_callable=fun1)
    end = EmptyOperator(task_id='end')

    start >> task4 >> end
