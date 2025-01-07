import logging
from faker import Faker
from faker.generator import random
from pydantic import ValidationError
from src.models import Office, Employee, ProductLine, Product, Customer, Order, OrderDetail, Payment
from utils.common_utils import write_to_csv

class DataGenerator:
    def __init__(self, db_manager, valid_data_percentage=80):
        self.db_manager = db_manager
        self.fake = Faker()
        self.max_lengths = {
            "addressLine1": 50,
            "country": 50,
            "territory": 50,
            "jobTitle": 50
        }
        self.valid_data_percentage = valid_data_percentage

    def is_valid_data(self):
        return random.randint(1, 100) <= self.valid_data_percentage

    def generate_offices(self, count=5):
        logging.info("Generating offices")
        office_codes = []
        office_data = []
        for _ in range(count):
            office_code = self.fake.unique.random_int(min=1, max=999999)
            office_codes.append(office_code)
            office = {
                "officeCode": office_code,
                "city": self.fake.city(),
                "phone": self.fake.phone_number(),
                "addressLine1": self.fake.address()[:self.max_lengths["addressLine1"]],
                "addressLine2": self.fake.secondary_address() if self.is_valid_data() else None,
                "state": self.fake.state() if self.is_valid_data() else None,
                "country": self.fake.country()[:self.max_lengths["country"]],
                "postalCode": self.fake.postcode(),
                "territory": self.fake.word()[:self.max_lengths["territory"]]
            }
            try:
                Office(**office)
                office_data.append(office)
            except ValidationError as e:
                logging.error(f"Validation error for office: {e}")

        # Write to CSV
        write_to_csv(office_data, 'offices.csv', office_data[0].keys())

        self.db_manager.executemany(
            "INSERT INTO offices (officeCode, city, phone, addressLine1, addressLine2, state, country, postalCode, territory) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [tuple(office.values()) for office in office_data]
        )
        logging.info(f"Generated {len(office_data)} offices")
        return office_codes

    def generate_employees(self, office_codes, count_per_office=100):
        logging.info("Generating employees")
        employee_numbers = []
        employee_data = []
        for office_code in office_codes:
            for _ in range(count_per_office):
                employee_number = self.fake.unique.random_int(min=1, max=999999)
                employee_numbers.append(employee_number)
                employee = {
                    "employeeNumber": employee_number,
                    "lastName": self.fake.last_name(),
                    "firstName": self.fake.first_name(),
                    "extension": self.fake.random_int(min=1000, max=9999),
                    "email": self.fake.email(),
                    "officeCode": office_code,
                    "reportsTo": random.choice(employee_numbers) if self.is_valid_data() else None,
                    "jobTitle": self.fake.job()[:self.max_lengths["jobTitle"]]
                }
                try:
                    Employee(**employee)
                    employee_data.append(employee)
                except ValidationError as e:
                    logging.error(f"Validation error for employee: {e}")

        # Write to CSV
        write_to_csv(employee_data, 'employees.csv', employee_data[0].keys())

        self.db_manager.executemany(
            "INSERT INTO employees (employeeNumber, lastName, firstName, extension, email, officeCode, reportsTo, jobTitle) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            [tuple(employee.values()) for employee in employee_data]
        )
        logging.info(f"Generated {len(employee_data)} employees")
        return employee_numbers

    def generate_orders_and_payments(self, customer_numbers, product_codes, count_per_customer=5):
        logging.info("Generating orders and payments")
        order_data = []
        order_detail_data = []
        payment_data = []
        existing_order_details = set()

        for customer_number in customer_numbers:
            for _ in range(count_per_customer):
                order_number = self.fake.unique.random_int(min=1, max=999999)
                order = {
                    "orderNumber": order_number,
                    "orderDate": str(self.fake.date_this_decade()),
                    "requiredDate": str(self.fake.date_this_decade()),
                    "shippedDate": str(self.fake.date_this_decade()) if self.is_valid_data() else None,
                    "status": "Shipped",
                    "comments": self.fake.text(max_nb_chars=200),
                    "customerNumber": customer_number
                }
                try:
                    Order(**order)
                    order_data.append(order)
                except ValidationError as e:
                    logging.error(f"Validation error for order: {e}")

                for _ in range(random.randint(1, 5)):
                    product_code = random.choice(product_codes)
                    order_detail = {
                        "orderNumber": order_number,
                        "productCode": product_code,
                        "quantityOrdered": random.randint(1, 100),
                        "priceEach": round(self.fake.random_number(digits=2), 2),
                        "orderLineNumber": random.randint(1, 10)
                    }
                    if (order_number, product_code) not in existing_order_details:
                        try:
                            OrderDetail(**order_detail)
                            order_detail_data.append(order_detail)
                            existing_order_details.add((order_number, product_code))
                        except ValidationError as e:
                            logging.error(f"Validation error for order detail: {e}")

                if self.is_valid_data():
                    payment = {
                        "customerNumber": customer_number,
                        "checkNumber": str(self.fake.unique.random_int(min=1, max=999999)),
                        "paymentDate": str(self.fake.date_this_decade()),
                        "amount": self.fake.random_number(digits=5)
                    }
                    try:
                        Payment(**payment)
                        payment_data.append(payment)
                    except ValidationError as e:
                        logging.error(f"Validation error for payment: {e}")

        # Write to CSV
        write_to_csv(order_data, 'orders.csv', order_data[0].keys())
        write_to_csv(order_detail_data, 'order_details.csv', order_detail_data[0].keys())
        write_to_csv(payment_data, 'payments.csv', payment_data[0].keys())

        self.db_manager.executemany(
            "INSERT INTO orders (orderNumber, orderDate, requiredDate, shippedDate, status, comments, customerNumber) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            [tuple(order.values()) for order in order_data]
        )
        logging.info(f"Inserted {len(order_data)} orders into the database")

        self.db_manager.executemany(
            "INSERT INTO orderdetails (orderNumber, productCode, quantityOrdered, priceEach, orderLineNumber) "
            "VALUES (%s, %s, %s, %s, %s)",
            [tuple(order_detail.values()) for order_detail in order_detail_data]
        )
        logging.info(f"Inserted {len(order_detail_data)} order details into the database")

        self.db_manager.executemany(
            "INSERT INTO payments (customerNumber, checkNumber, paymentDate, amount) "
            "VALUES (%s, %s, %s, %s)",
            [tuple(payment.values()) for payment in payment_data]
        )
        logging.info(f"Inserted {len(payment_data)} payments into the database")
        logging.info("Finished generating orders and payments")

    def update_employee_reports(self, employee_numbers):
        logging.info("Updating employee reports")
        update_data = []
        for employee_number in employee_numbers:
            if self.is_valid_data():
                reports_to = random.choice(employee_numbers)
                if reports_to != employee_number:  # Ensure an employee does not report to themselves
                    update_data.append((reports_to, employee_number))
        self.db_manager.executemany(
            "UPDATE employees SET reportsTo = %s WHERE employeeNumber = %s",
            update_data
        )
        logging.info(f"Updated {len(update_data)} employee reports")

    def generate_product_lines(self, count=5):
        logging.info("Generating product lines")
        product_line_data = []
        for _ in range(count):
            product_line = {
                "productLine": self.fake.unique.word(),
                "textDescription": self.fake.text(max_nb_chars=100)
            }
            try:
                ProductLine(**product_line)
                product_line_data.append(product_line)
            except ValidationError as e:
                logging.error(f"Validation error for product line: {e}")

        # Write to CSV
        write_to_csv(product_line_data, 'product_lines.csv', product_line_data[0].keys())

        self.db_manager.executemany(
            "INSERT INTO productlines (productLine, textDescription) VALUES (%s, %s)",
            [tuple(pl.values()) for pl in product_line_data]
        )
        logging.info(f"Generated {len(product_line_data)} product lines")
        return [pl["productLine"] for pl in product_line_data]

    def generate_products(self, product_lines, count_per_line=5):
        logging.info("Generating products")
        product_data = []
        for product_line in product_lines:
            for _ in range(count_per_line):
                product = {
                    "productCode": self.fake.unique.random_int(min=1, max=999999),
                    "productName": self.fake.word(),
                    "productLine": product_line,
                    "productScale": self.fake.random_int(min=1, max=10),
                    "productVendor": self.fake.company(),
                    "productDescription": self.fake.text(max_nb_chars=200),
                    "quantityInStock": self.fake.random_int(min=1, max=1000),
                    "buyPrice": round(self.fake.random_number(digits=2), 2),
                    "MSRP": round(self.fake.random_number(digits=2), 2)
                }
                try:
                    Product(**product)
                    product_data.append(product)
                except ValidationError as e:
                    logging.error(f"Validation error for product: {e}")

        # Write to CSV
        write_to_csv(product_data, 'products.csv', product_data[0].keys())

        self.db_manager.executemany(
            "INSERT INTO products (productCode, productName, productLine, productScale, productVendor, productDescription, quantityInStock, buyPrice, MSRP) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [tuple(product.values()) for product in product_data]
        )
        logging.info(f"Generated {len(product_data)} products")
        return [p["productCode"] for p in product_data]

    def generate_customers(self, employee_numbers, count=100):
        logging.info("Generating customers")
        customer_data = []
        customer_numbers = []
        for _ in range(count):
            customer_number = self.fake.unique.random_int(min=1, max=999999)
            customer_numbers.append(customer_number)
            customer = {
                "customerNumber": customer_number,
                "customerName": self.fake.company(),
                "contactLastName": self.fake.last_name(),
                "contactFirstName": self.fake.first_name(),
                "phone": self.fake.phone_number(),
                "addressLine1": self.fake.address()[:self.max_lengths["addressLine1"]],
                "addressLine2": self.fake.secondary_address() if self.is_valid_data() else None,
                "city": self.fake.city(),
                "state": self.fake.state() if self.is_valid_data() else None,
                "postalCode": self.fake.postcode(),
                "country": self.fake.country()[:self.max_lengths["country"]],
                "salesRepEmployeeNumber": random.choice(employee_numbers) if self.is_valid_data() else None,
                "creditLimit": round(self.fake.random_number(digits=5), 2)
            }
            try:
                Customer(**customer)
                customer_data.append(customer)
            except ValidationError as e:
                logging.error(f"Validation error for customer: {e}")

        # Write to CSV
        write_to_csv(customer_data, 'customers.csv', customer_data[0].keys())

        self.db_manager.executemany(
            "INSERT INTO customers (customerNumber, customerName, contactLastName, contactFirstName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [tuple(customer.values()) for customer in customer_data]
        )
        logging.info(f"Generated {len(customer_data)} customers")
        return customer_numbers

    def generate_data_for_table(self, table_name, count=100):
        logging.info(f"Generating data for table: {table_name}")
        schema = self.db_manager.get_table_schema(table_name)
        data = []
        for _ in range(count):
            row = {}
            for column in schema:
                column_name = column[0]
                column_type = column[1]
                if "int" in column_type:
                    row[column_name] = self.fake.random_int(min=1, max=999999)
                elif "varchar" in column_type or "text" in column_type:
                    row[column_name] = self.fake.word()
                elif "date" in column_type:
                    row[column_name] = str(self.fake.date_this_decade())
                elif "float" in column_type or "double" in column_type:
                    row[column_name] = round(self.fake.random_number(digits=2), 2)
                else:
                    row[column_name] = self.fake.word()
            data.append(row)

        # Write to CSV
        write_to_csv(data, f'{table_name}.csv', data[0].keys())

        # Insert into database
        columns = ", ".join(data[0].keys())
        placeholders = ", ".join(["%s"] * len(data[0]))
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        self.db_manager.executemany(query, [tuple(row.values()) for row in data])
        logging.info(f"Generated {len(data)} rows for table: {table_name}")