import mysql.connector

class DatabaseManager:
    def __init__(self, host, user, password, database):
        self.connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        self.cursor = self.connection.cursor()

    def get_table_schema(self, table_name):
        self.cursor.execute(f"DESCRIBE {table_name}")
        return self.cursor.fetchall()

    def reset_tables(self, tables):
        self.cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in tables:
            self.cursor.execute(f"TRUNCATE TABLE {table}")
        self.cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        self.connection.commit()

    def executemany(self, query, params_list):
        self.cursor.executemany(query, params_list)

    def commit(self):
        self.connection.commit()

    def close(self):
        self.cursor.close()
        self.connection.close()