import re
from collections.abc import AsyncIterator
from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine
from db.config import DBConfig

#import asyncio

#obtencion de la url de la bd
db_url = re.sub(
    r'^postgresql:',
    'postgresql+psycopg:',
    DBConfig.database_url
)

engine = create_async_engine(db_url, echo=True,pool_pre_ping=True)


async def get_db() -> AsyncIterator[AsyncConnection]:
    """Abre una conexión con transacción por petición.

    Commit automático si el endpoint termina bien; rollback si lanza cualquier excepción.
    """
    async with engine.begin() as conn:
        yield conn



DbConn = Annotated[AsyncConnection, Depends(get_db, scope="function")]
