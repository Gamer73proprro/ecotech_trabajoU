from mysql.connector import Error

from models.staff.person import Person


class PersonRepository:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def get_person_by_id(self, person_id: int) -> Person | None:
        if isinstance(person_id, bool) or not isinstance(person_id, int) or person_id <= 0:
            raise ValueError("Person ID must be a positive integer.")

        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "SELECT first_name, last_name FROM Person WHERE id = %s",
                (person_id,),
            )
            result = cursor.fetchone()
            if result:
                return Person(first_name=result[0], last_name=result[1])
            return None
        except Error:
            raise
        finally:
            cursor.close()

    def create_person(self, first_name: str, last_name: str) -> int:
        if not isinstance(first_name, str) or not isinstance(last_name, str):
            raise ValueError("First name and last name must be strings.")
        if not first_name or not last_name:
            raise ValueError("First name and last name cannot be empty.")

        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO Person (first_name, last_name) VALUES (%s, %s)",
                (first_name, last_name),
            )
            self.db_connection.commit()
            return cursor.lastrowid
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def update_person(self, person_id: int, first_name: str, last_name: str) -> None:
        if not isinstance(person_id, int) or person_id <= 0:
            raise ValueError("Person ID must be a positive integer.")
        if not isinstance(first_name, str) or not isinstance(last_name, str):
            raise ValueError("First name and last name must be strings.")
        if not first_name or not last_name:
            raise ValueError("First name and last name cannot be empty.")

        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "UPDATE Person SET first_name = %s, last_name = %s WHERE id = %s",
                (first_name, last_name, person_id),
            )
            self.db_connection.commit()
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()
