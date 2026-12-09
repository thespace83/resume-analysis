import logging

from aiogram import Bot
from aiogram.types import Document

from repositories.data_base_repository import DataBaseRepository
from repositories.resumes_repository import ResumesRepository
from utils.file_service import extract_context, get_document_url, remove_document
from utils.publish_resume import download_document


async def find_similar_document(
        bot: Bot,
        repo: DataBaseRepository,
        document: Document,
) -> list[int]:
    await download_document(bot, document)

    context = extract_context(get_document_url(document))
    remove_document(get_document_url(document))

    await repo.write_closed_document_terms(context)

    similar_resumes: list[int] = await repo.find_similar_resumes()

    logging.info(f"similar_resumes: {similar_resumes}")

    return similar_resumes
