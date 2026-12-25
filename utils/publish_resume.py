import asyncio

from aiogram import Bot
from aiogram.types import Document

from exeptions.not_open_resume import NotOpenResume
from exeptions.resume_exists import ResumeExists
from models.resume import Resume
from repositories.data_base_repository import DataBaseRepository
from utils.ai.ai import get_resume
from utils.file_service import extract_context, download_document, get_document_url


async def publish_document(
        bot: Bot,
        repo: DataBaseRepository,
        document: Document,
) -> int:
    await download_document(bot, document)

    def _process() -> Resume:
        document_url: str = get_document_url(document)
        context: str = extract_context(document_url)
        return get_resume(document_url, context)

    resume = await asyncio.to_thread(_process)
    if resume.name == "":
        raise NotOpenResume

    resume_id: int = await repo.create_resume(resume)

    similar_resumes = await repo.find_similar_resumes(resume_id)
    if len(similar_resumes) != 0:
        await repo.delete(resume_id)
        raise ResumeExists(similar_resumes)

    return resume_id
