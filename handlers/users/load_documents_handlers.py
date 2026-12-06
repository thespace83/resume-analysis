from __future__ import annotations

from typing import Optional

from aiogram import F, Router, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from repositories.data_base_repository import DataBaseRepository
from states import LoadResumeState, MenuState
from utils.messages.find_documents import activate_find_document
from utils.messages.load_document import load_open_document, load_closed_document, start_load_documents, \
    activate_load_closed_document
from utils.messages.menu import activate_main_menu

router = Router(name="users:load")


@router.message(MenuState.menu, F.text == "Загрузка Закрытого Резюме")
async def load_closed_document_handler(
        message: Message,
        state: FSMContext,
) -> None:
    await activate_load_closed_document(message, state)


@router.message(LoadResumeState.waiting_for_close_document, F.text == "Отмена")
async def cancel_load_closed_document_handler(
        message: Message,
        state: FSMContext,
        repo: DataBaseRepository,
) -> None:
    await activate_main_menu(message, state, repo)


@router.message(LoadResumeState.waiting_for_close_document, F.document)
async def closed_document_delivered_handler(
        message: Message,
        bot: Bot,
        state: FSMContext,
        repo: DataBaseRepository,
        media_events: Optional[list[Message]] = None,
) -> None:
    messages = media_events or [message]

    for msg in messages:
        await load_closed_document(bot, state, msg, repo)
    await activate_find_document(message, state, repo)


@router.message(F.document)
async def open_document_delivered_handler(
        message: Message,
        bot: Bot,
        state: FSMContext,
        repo: DataBaseRepository,
        media_events: Optional[list[Message]] = None,
) -> None:
    messages = media_events or [message]

    await start_load_documents(message, repo, state)
    for msg in messages:
        await load_open_document(bot, msg, repo)
