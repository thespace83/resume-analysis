"""Simple logging middleware — logs every incoming message."""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    async def __call__(
            self,
            handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
            event: TelegramObject,
            data: dict[str, Any],
    ) -> Any:
        logger.debug(f"Handler \"{data["handler"].callback.__name__}\" executed.")
        if isinstance(event, Message) and event.from_user:
            logger.info(
                "Message from %s (%s) state: %s. Message: %r",
                event.from_user.id,
                event.from_user.full_name,
                await data["state"].get_state(),
                event.text,
            )
        return await handler(event, data)
