from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from datetime import datetime
from dag5.helper.helper import fun5

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 0
}

with DAG(
    dag_id='dag5',
    default_args=default_args,
    schedule_interval='*/2 * * * *',
    catchup=False,
    start_date=datetime(2021, 1, 1),
    tags=['auto'],
    description='DAG to clean and load data from table1 to table2'
) as dag:

    start = EmptyOperator(task_id='start')

    task5 = PythonOperator(
        task_id='task5',
        python_callable=fun5
    )

    end = EmptyOperator(task_id='end')

    start >> task5 >> end
