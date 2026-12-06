import asyncio

from aiogram import Bot
from aiogram.types import Document

from exeptions.not_open_resume import NotOpenResume
from models.resume import Resume
from repositories.data_base_repository import DataBaseRepository
from repositories.resumes_repository import ResumesRepository
from utils.ai.ai import get_resume
from utils.file_service import extract_context, download_document, get_document_url
from utils.tokenization import tokenization


async def publish_document(
        bot: Bot,
        repo: DataBaseRepository,
        document: Document,
):
    await download_document(bot, document)

    def _process() -> Resume:
        document_url: str = get_document_url(document)
        context: str = extract_context(document_url)
        return get_resume(document_url, context)

    resume = await asyncio.to_thread(_process)
    if resume.name == "":
        raise NotOpenResume
    resume_id = await repo.create_resume(resume)
    await repo.apply_tokenization(resume_id, tokenization(resume.context))
