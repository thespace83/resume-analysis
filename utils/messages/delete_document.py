from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from keyboards.default import get_delete_keyboard
from models.resume import Resume
from repositories.data_base_repository import DataBaseRepository
from states import DeleteResumeState
from utils.file_service import remove_document
from utils.messages.find_documents import activate_find_document


async def activate_delete_menu(
        message: Message,
        state: FSMContext,
) -> None:
    await state.set_state(DeleteResumeState.accept)
    await message.answer(
        text="Вы уверены, что хотите удалить резюме?",
        reply_markup=get_delete_keyboard())


async def delete_document(
        message: Message,
        state: FSMContext,
        repo: DataBaseRepository,
) -> None:
    resume_id: int = int(await state.get_value("target"))
    resume: Resume | None = await repo.get_resume(resume_id)
    if not resume:
        raise

    await repo.delete(resume_id)
    remove_document(resume.document_url)
    await message.answer(text=f"Резюме #{resume_id} удалено")
    await activate_find_document(message, state, repo)
