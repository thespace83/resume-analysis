"""Handles the /start command."""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from repositories.data_base_repository import DataBaseRepository
from repositories.resumes_repository import ResumesRepository
from utils.messages.menu import activate_main_menu

router = Router(name="users:start")


@router.message(CommandStart())
async def start_handler(
        message: Message,
        state: FSMContext,
        repo: DataBaseRepository,
) -> None:
    await activate_main_menu(message, state, repo)
