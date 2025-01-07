from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import logging
import subprocess

def run_data_generation_script():
    try:
        subprocess.run(['python', 'src/data_generator.py'], check=True)
    except subprocess.CalledProcessError as e:
        logging.error(f"Data generation script failed with error: {e}")
        raise

default_args = {
    'owner': 'anandtopu',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'data_generation_dag',
    default_args=default_args,
    description='A DAG to run data generation script every 2 weeks on Sunday',
    schedule_interval='0 0 * * 0/14',  # Every 2 weeks on Sunday at midnight
    start_date=datetime(2024, 12, 1),
    catchup=False,
)

run_data_generation = PythonOperator(
    task_id='run_data_generation',
    python_callable=run_data_generation_script,
    dag=dag,
)