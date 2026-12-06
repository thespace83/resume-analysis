"""Echoes any text message back to the sender."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from repositories.data_base_repository import DataBaseRepository
from repositories.resumes_repository import ResumesRepository
from states import LoadResumeState
from utils.messages.menu import activate_main_menu

router = Router(name="users:echo")


@router.message(LoadResumeState.waiting_for_close_document, F.text)
async def load_closed_document_echo_handler(
        message: Message,
) -> None:
    await message.answer("Загрузите документ или используйте \"Отмена\"")


@router.message()
async def no_actions_handler(
        message: Message,
        state: FSMContext,
        repo: DataBaseRepository,
) -> None:
    await activate_main_menu(message, state, repo)
