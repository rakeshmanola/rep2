from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from datetime import datetime
from dag6.helper.helper import fun6

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 0
}

with DAG(
    dag_id='dag6',
    default_args=default_args,
    schedule_interval='*/3 * * * *',
    catchup=False,
    start_date=datetime(2021, 1, 1),
    tags=['auto'],
    description='DAG to sync new records from Vertica to Snowflake'
) as dag:

    start = EmptyOperator(task_id='start')

    task6 = PythonOperator(
        task_id='task6',
        python_callable=fun6,
        dag=dag
    )

    end = EmptyOperator(task_id='end')

    start >> task6 >> end
