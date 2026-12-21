import logging
import traceback
from typing import Callable, Dict, Any, Awaitable

import aiomysql
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from data.config import settings
from repositories.data_base_repository import DataBaseRepository


async def get_pool() -> aiomysql.Pool:
    return await aiomysql.create_pool(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        db=settings.DB_NAME,
        autocommit=True,
        minsize=1,
        maxsize=10,
    )


class DbSessionMiddleware(BaseMiddleware):
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool = pool
        self.repo = DataBaseRepository(pool)

    async def __call__(
            self,
            handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
            event: TelegramObject,
            data: Dict[str, Any],
    ) -> Any:
        logging.info("SQL Middleware start execution")
        try:
            async with self.pool.acquire() as conn:
                data["repo"] = DataBaseRepository(self.pool)
                data["conn"] = conn

                logging.info("SQL Middleware end execution")
                return await handler(event, data)
        except Exception as exc:
            traceback.print_exc()
