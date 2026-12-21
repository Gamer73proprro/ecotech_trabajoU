from pathlib import Path
from database.conection import connect_database

SCHEMA_FILE = Path(__file__).with_name("schema.sql")

def initialize_database() -> None:
    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")
    if not schema_sql.strip():
        raise ValueError(f"El archivo de esquema está vacío: {SCHEMA_FILE}")

    connection = connect_database()
    try:
        with connection.cursor() as cursor:
            cursor.execute(schema_sql, map_results=True)
            while cursor.nextset():
                pass
        connection.commit()
    finally:
        connection.close()