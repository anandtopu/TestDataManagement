import logging
from src import DatabaseManager, DataGenerator, read_config
from utils.common_utils import generate_html_report

def main():
    """
    Main function to generate and inject data into the database.
    """
    logging.basicConfig(level=logging.INFO)
    config = read_config()

    # Initialize the DatabaseManager with database configuration
    db_manager = DatabaseManager(
        host=config['database']['host'],
        user=config['database']['user'],
        password=config['database']['password'],
        database=config['database']['database']
    )

    # Retrieve the valid data percentage from the config, defaulting to 80 if not found
    valid_data_percentage = int(config['generation'].get('valid_data_percentage', 80))

    # Initialize the DataGenerator with the DatabaseManager and valid data percentage
    data_generator = DataGenerator(db_manager, valid_data_percentage)

    # List of tables to reset before data generation
    tables = ["orderdetails", "orders", "payments", "customers", "products", "productlines", "employees", "offices"]
    db_manager.reset_tables(tables)

    # Retrieve generation counts from the config
    office_count = int(config['generation']['office_count'])
    employee_count_per_office = int(config['generation']['employee_count_per_office'])
    product_line_count = int(config['generation']['product_line_count'])
    product_count_per_line = int(config['generation']['product_count_per_line'])
    customer_count = int(config['generation']['customer_count'])
    order_count_per_customer = int(config['generation']['order_count_per_customer'])

    # Collect statistics
    stats = {
        "offices": office_count,
        "employees": office_count * employee_count_per_office,
        "product_lines": product_line_count,
        "products": product_line_count * product_count_per_line,
        "customers": customer_count,
        "orders": customer_count * order_count_per_customer
    }

    # Generate and insert data into the database
    office_codes = data_generator.generate_offices(count=office_count)
    employee_numbers = data_generator.generate_employees(office_codes, count_per_office=employee_count_per_office)
    data_generator.update_employee_reports(employee_numbers)
    product_lines = data_generator.generate_product_lines(count=product_line_count)
    product_codes = data_generator.generate_products(product_lines, count_per_line=product_count_per_line)
    customer_numbers = data_generator.generate_customers(employee_numbers=employee_numbers, count=customer_count)
    data_generator.generate_orders_and_payments(customer_numbers, product_codes, count_per_customer=order_count_per_customer)

    # Commit the changes and close the database connection
    db_manager.commit()
    db_manager.close()
    logging.info("Data generation and injection completed successfully.")

    # Generate HTML report
    generate_html_report(stats)

if __name__ == "__main__":
    main()