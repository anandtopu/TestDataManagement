import logging
import configparser
import mysql.connector
from faker import Faker
import random

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DatabaseManager:
    def __init__(self, config):
        self.db = mysql.connector.connect(
            host=config['host'],
            user=config['user'],
            password=config['password'],
            database=config['database']
        )
        self.cursor = self.db.cursor()
        logging.info("Connected to the database")

    def execute(self, query, params=None):
        self.cursor.execute(query, params or ())
        logging.debug(f"Executed query: {query}")

    def executemany(self, query, params_list):
        self.cursor.executemany(query, params_list)
        logging.debug(f"Executed many queries: {query}")

    def commit(self):
        self.db.commit()
        logging.info("Committed changes to the database")

    def close(self):
        self.db.close()
        logging.info("Closed the database connection")

    def reset_tables(self, tables):
        self.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in tables:
            self.execute(f"DELETE FROM {table}")
            logging.info(f"Reset table: {table}")
        self.execute("SET FOREIGN_KEY_CHECKS = 1")
        self.commit()

class DataGenerator:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.fake = Faker()
        self.max_lengths = {"addressLine1": 50, "country": 50, "territory": 50, "jobTitle": 50}

    def generate_offices(self, count=5):
        office_data = [(self.fake.unique.random_int(1, 999999), self.fake.city(), self.fake.phone_number(),
                        self.fake.address()[:50], self.fake.secondary_address(), self.fake.state(),
                        self.fake.country()[:50], self.fake.postcode(), self.fake.word()[:50]) for _ in range(count)]
        self.db_manager.executemany(
            "INSERT INTO offices (officeCode, city, phone, addressLine1, addressLine2, state, country, postalCode, territory) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)", office_data)
        logging.info(f"Generated {count} offices")
        return [data[0] for data in office_data]

    def generate_employees(self, office_codes, count_per_office=100):
        employee_data = [(self.fake.unique.random_int(1, 999999), self.fake.last_name(), self.fake.first_name(),
                          self.fake.random_int(1000, 9999), self.fake.email(), office_code, None,
                          self.fake.job()[:50]) for office_code in office_codes for _ in range(count_per_office)]
        self.db_manager.executemany(
            "INSERT INTO employees (employeeNumber, lastName, firstName, extension, email, officeCode, reportsTo, jobTitle) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", employee_data)
        logging.info(f"Generated {len(employee_data)} employees")
        return [data[0] for data in employee_data]

    def update_employee_reports(self, employee_numbers):
        update_data = [(random.choice([None] + employee_numbers), emp_num) for emp_num in employee_numbers]
        self.db_manager.executemany("UPDATE employees SET reportsTo = %s WHERE employeeNumber = %s", update_data)
        logging.info("Updated employee reports")

    def generate_product_lines(self, count=50):
        product_line_data = [(self.fake.unique.word(), self.fake.text(200)) for _ in range(count)]
        self.db_manager.executemany("INSERT INTO productlines (productLine, textDescription) VALUES (%s, %s)", product_line_data)
        logging.info(f"Generated {count} product lines")
        return [data[0] for data in product_line_data]

    def generate_products(self, product_lines, count_per_line=500):
        product_data = [(self.fake.unique.random_int(1, 999999), self.fake.word(), product_line, self.fake.random_int(1, 10),
                         self.fake.company(), self.fake.text(200), self.fake.random_int(1, 1000),
                         round(self.fake.random_number(digits=2), 2), round(self.fake.random_number(digits=2), 2))
                        for product_line in product_lines for _ in range(count_per_line)]
        self.db_manager.executemany(
            "INSERT INTO products (productCode, productName, productLine, productScale, productVendor, productDescription, "
            "quantityInStock, buyPrice, MSRP) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)", product_data)
        logging.info(f"Generated {len(product_data)} products")
        return [data[0] for data in product_data]

    def generate_customers(self, count=10000, employee_numbers=None):
        customer_data = [(self.fake.unique.random_int(1, 999999), self.fake.company(), self.fake.last_name(),
                          self.fake.first_name(), self.fake.phone_number(), self.fake.address()[:50],
                          self.fake.secondary_address(), self.fake.city(), self.fake.state(), self.fake.postcode(),
                          self.fake.country()[:50], random.choice([None] + employee_numbers),
                          round(self.fake.random_number(digits=2), 2)) for _ in range(count)]
        self.db_manager.executemany(
            "INSERT INTO customers (customerNumber, customerName, contactLastName, contactFirstName, phone, addressLine1, addressLine2, "
            "city, state, postalCode, country, salesRepEmployeeNumber, creditLimit) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            customer_data)
        logging.info(f"Generated {count} customers")
        return [data[0] for data in customer_data]

    def generate_orders_and_payments(self, customer_numbers, product_codes):
        order_data = []
        order_detail_data = []
        payment_data = []
        for customer_number in customer_numbers:
            for _ in range(10):
                order_number = self.fake.unique.random_int(1, 999999)
                order_data.append((order_number, self.fake.date_this_year(), self.fake.date_this_year(),
                                   self.fake.date_this_year(), random.choice(["Shipped", "Resolved", "Cancelled",
                                   "On Hold", "Disputed"]), self.fake.text(200), customer_number))
                for _ in range(random.randint(1, 5)):
                    product_code = random.choice(product_codes)
                    order_detail_data.append((order_number, product_code, random.randint(1, 100),
                                              round(self.fake.random_number(digits=2), 2), random.randint(1, 10)))
                for _ in range(2):
                    if random.choice([True, False]):
                        check_number = self.fake.unique.random_int(1, 999999)
                        payment_data.append((customer_number, check_number, self.fake.date_this_year(),
                                             round(self.fake.random_number(digits=2), 2)))
        self.db_manager.executemany(
            "INSERT INTO orders (orderNumber, orderDate, requiredDate, shippedDate, status, comments, customerNumber) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)", order_data)
        self.db_manager.executemany(
            "INSERT INTO orderdetails (orderNumber, productCode, quantityOrdered, priceEach, orderLineNumber) "
            "VALUES (%s, %s, %s, %s, %s)", order_detail_data)
        self.db_manager.executemany(
            "INSERT INTO payments (customerNumber, checkNumber, paymentDate, amount) VALUES (%s, %s, %s, %s)", payment_data)
        logging.info("Generated orders and payments")

def main():
    config = configparser.ConfigParser()
    config.read('config.ini')['database']

    db_manager = DatabaseManager(config)
    data_generator = DataGenerator(db_manager)

    tables = ["orderdetails", "orders", "payments", "customers", "products", "productlines", "employees", "offices"]
    db_manager.reset_tables(tables)

    office_codes = data_generator.generate_offices()
    employee_numbers = data_generator.generate_employees(office_codes)
    data_generator.update_employee_reports(employee_numbers)
    product_lines = data_generator.generate_product_lines()
    product_codes = data_generator.generate_products(product_lines)
    customer_numbers = data_generator.generate_customers(employee_numbers=employee_numbers)
    data_generator.generate_orders_and_payments(customer_numbers, product_codes)

    db_manager.commit()
    db_manager.close()
    logging.info("Data generation and injection completed successfully.")

if __name__ == "__main__":
    main()