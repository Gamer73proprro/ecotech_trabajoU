import os
from pathlib import Path
from typing import Union
from urllib.parse import unquote, urlsplit

import mysql.connector
from dotenv import load_dotenv
from mysql.connector.abstracts import MySQLConnectionAbstract
from mysql.connector.pooling import PooledMySQLConnection

PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

def connect_database() -> Union[PooledMySQLConnection, MySQLConnectionAbstract]:
    database_url = os.getenv("DB_URL")
    if not database_url:
        raise RuntimeError("La variable de entorno DB_URL no está configurada.")

    parsed_url = urlsplit(database_url)
    if (
        parsed_url.scheme != "mysql"
        or not parsed_url.hostname
        or not parsed_url.username
        or not parsed_url.path.strip("/")
    ):
        raise ValueError(
            "DB_URL debe tener el formato "
            "mysql://usuario:contraseña@host:puerto/base_de_datos."
        )

    try:
        port = parsed_url.port or 3306
    except ValueError as error:
        raise ValueError("DB_URL contiene un puerto inválido.") from error

    return mysql.connector.connect(
        host=parsed_url.hostname,
        port=port,
        user=unquote(parsed_url.username),
        password=unquote(parsed_url.password or ""),
        database=unquote(parsed_url.path.lstrip("/")),
    )
