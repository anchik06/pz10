import mysql.connector
import psycopg2
from mysql.connector import Error as MySQLError
from psycopg2 import Error as PostgresError

class DatabaseAccessTester:
    def __init__(self, db_type='mysql'):
        self.db_type = db_type

        self.configs = {
            'mysql': {
                'admin': {'host': 'localhost', 'database': 'educational_process', 'user': 'admin_user', 'password': 'admin123'},
                'observer': {'host': 'localhost', 'database': 'educational_process', 'user': 'observer_user', 'password': 'observer123'},
                'operator': {'host': 'localhost', 'database': 'educational_process', 'user': 'operator_user', 'password': 'operator123'}
            },
            'postgresql': {
                'admin': {'host': 'localhost', 'dbname': 'educational_process', 'user': 'admin_user', 'password': 'admin123'},
                'observer': {'host': 'localhost', 'dbname': 'educational_process', 'user': 'observer_user', 'password': 'observer123'},
                'operator': {'host': 'localhost', 'dbname': 'educational_process', 'user': 'operator_user', 'password': 'operator123'}
            }
        }

    def connect(self, user_type):
        try:
            if self.db_type == 'mysql':
                connection = mysql.connector.connect(**self.configs['mysql'][user_type])
                cursor = connection.cursor()
                cursor.execute("SET ROLE ALL;")
                cursor.close()

            else:
                connection = psycopg2.connect(**self.configs['postgresql'][user_type])
                connection.autocommit = True  #важно для PostgreSQL

            print(f"подключение как {user_type}")
            return connection

        except (MySQLError, PostgresError) as e:
            print(f"ошибка подключения как {user_type}: {e}")
            return None

    def execute_query(self, connection, query, description):
        try:
            cursor = connection.cursor()
            cursor.execute(query)
            if cursor.description:
                results = cursor.fetchall()
                print(f"\n✓ {description}")
                print(f"найдено записей: {len(results)}")
                if results:
                    print(f"пример: {results[0]}")
            else:
                connection.commit()
                print(f"\n {description} выполнено")

            cursor.close()
            return True

        except (MySQLError, PostgresError) as e:
            print(f"\n✗ {description}")
            print(f"ошибка: {e}")
            return False

    def test_user_access(self, user_type):
        print(f"\nТЕСТ: {user_type.upper()}")

        connection = self.connect(user_type)
        if not connection:
            return

        if user_type == 'admin':
            self.execute_query(connection, "SELECT * FROM groups LIMIT 2", "ADMIN: SELECT groups")
            self.execute_query(connection, "SELECT * FROM students LIMIT 2", "ADMIN: SELECT students")
            self.execute_query(connection, "INSERT INTO groups (group_name) VALUES ('Тест-99')", "ADMIN: INSERT groups")
            self.execute_query(connection, "SELECT * FROM vw_student_grades LIMIT 2", "ADMIN: SELECT view")
            self.execute_query(connection, "DELETE FROM groups WHERE group_name = 'Тест-99'", "ADMIN: DELETE groups")

        elif user_type == 'observer':
            self.execute_query(connection, "SELECT * FROM vw_student_grades LIMIT 2", "OBSERVER: SELECT view (OK)")
            self.execute_query(connection, "SELECT * FROM groups LIMIT 2", "OBSERVER: SELECT groups (DENY)")
            self.execute_query(connection, "SELECT * FROM vw_student_groups LIMIT 2", "OBSERVER: SELECT other view (DENY)")
            self.execute_query(connection, "UPDATE grades SET grade_value = '5' WHERE grade_id = 1", "OBSERVER: UPDATE (DENY)")

        elif user_type == 'operator':
            self.execute_query(connection, "SELECT * FROM vw_student_groups LIMIT 2", "OPERATOR: SELECT view1")
            self.execute_query(connection, "SELECT * FROM vw_subject_teachers LIMIT 2", "OPERATOR: SELECT view2")
            self.execute_query(connection, "SELECT * FROM vw_student_grades LIMIT 2", "OPERATOR: SELECT view3")
            self.execute_query(connection, "UPDATE grades SET grade_value = '5' WHERE grade_id = 1", "OPERATOR: UPDATE grades (OK)")
            self.execute_query(connection, "SELECT * FROM students LIMIT 2", "OPERATOR: SELECT students (DENY)")
            self.execute_query(connection, "UPDATE students SET full_name = 'Test' WHERE student_id = 1", "OPERATOR: UPDATE students (DENY)")

        connection.close()


def main():
    print("учет учебного процесса")

    db_type = input("\nвыберите СУБД (mysql/postgresql): ").lower().strip()

    if db_type not in ['mysql', 'postgresql']:
        print("неверный выбор, используем MySQL")
        db_type = 'mysql'

    tester = DatabaseAccessTester(db_type)

    tester.test_user_access('admin')
    tester.test_user_access('observer')
    tester.test_user_access('operator')


if __name__ == "__main__":
    main()