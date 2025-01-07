import argparse
import logging
from src import DatabaseManager, DataGenerator, read_config
from utils.common_utils import generate_html_report

def main():
    parser = argparse.ArgumentParser(description="Data Generation CLI")
    parser.add_argument('--config', type=str, help='Path to the configuration file', default=None)
    parser.add_argument('--generate', type=str, help='Comma-separated list of tables to generate data for', default='all')
    parser.add_argument('--count', type=int, help='Number of records to generate per table', default=100)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    config = read_config(args.config)

    db_manager = DatabaseManager(
        host=config['database']['host'],
        user=config['database']['user'],
        password=config['database']['password'],
        database=config['database']['database']
    )

    valid_data_percentage = int(config['generation'].get('valid_data_percentage', 80))
    data_generator = DataGenerator(db_manager, valid_data_percentage)

    tables_to_generate = args.generate.split(',') if args.generate != 'all' else [
        "offices", "employees", "productlines", "products", "customers", "orders", "orderdetails", "payments"
    ]

    for table in tables_to_generate:
        data_generator.generate_data_for_table(table, count=args.count)

    db_manager.commit()
    db_manager.close()
    logging.info("Data generation completed successfully.")

if __name__ == "__main__":
    main()