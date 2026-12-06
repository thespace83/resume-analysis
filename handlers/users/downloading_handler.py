from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from repositories.data_base_repository import DataBaseRepository
from repositories.resumes_repository import ResumesRepository
from states import FindResumeState
from utils.messages.downloading_documents import downloading_documents

router = Router(name="users:downloading")


@router.message(FindResumeState.watching, F.text == "Скачать")
async def download_handler(
        message: Message,
        state: FSMContext,
        repo: DataBaseRepository,
) -> None:
    await downloading_documents(message, state, repo)
