import logging
import traceback

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, Document

from exeptions.incorrect_document import IncorrectDocument
from exeptions.not_open_resume import NotOpenResume
from exeptions.resume_exists import ResumeExists
from keyboards.default import get_cancel_keyboard
from repositories.data_base_repository import DataBaseRepository
from states import LoadResumeState, MenuState
from utils.closed_resume import find_similar_document
from utils.messages.menu import activate_main_menu
from utils.publish_resume import publish_document


async def activate_load_closed_document(
        message: Message,
        state: FSMContext,
) -> None:
    await state.set_state(LoadResumeState.waiting_for_close_document)
    await message.answer(
        "Загрузите один документ\n\nДоступные форматы: pdf, docx",
        reply_markup=get_cancel_keyboard(),
    )


async def start_load_documents(
        message: Message,
        repo: DataBaseRepository,
        state: FSMContext,
) -> None:
    await state.set_state(MenuState.menu)
    await message.answer(
        "Документы обрабатывается и через некоторое время будут доступны",
    )
    await activate_main_menu(message, state, repo)


async def load_document(
        message: Message,
) -> Document:
    if message.document is None:
        logging.error("The document has not been delivered.")
        raise

    document = message.document
    logging.debug(f"The user uploaded a new document: {document}")

    document_name = document.file_name

    if not is_document_correct(document):
        await message.answer(
            f"Не удалось загрузить документ {document_name}"
            "Бот поддерживает форматы .pdf и .docx"
            "Максимальный размер файла 20МБ",
        )
        raise IncorrectDocument
    return document


async def load_closed_document(
        bot: Bot,
        state: FSMContext,
        message: Message,
        repo: DataBaseRepository,
) -> None:
    try:
        document: Document = await load_document(message)
        try:
            similar_with_target: list[int] = await find_similar_document(bot, repo, document)
            similar_resumes: list[int] | None = await state.get_value("targets")
            if similar_resumes is None:
                similar_resumes = []
            similar_resumes += similar_with_target
            await state.update_data(targets=similar_resumes)
        except Exception as err:
            logging.error(err)
            traceback.print_exc()
    except IncorrectDocument:
        pass


async def load_open_document(
        bot: Bot,
        message: Message,
        repo: DataBaseRepository,
) -> None:
    try:
        document: Document = await load_document(message)

        try:
            await publish_document(bot, repo, document)
        except NotOpenResume:
            await message.reply(
                text=f"Документ {document.file_name} не открытое резюме",
            )
        except ResumeExists as err:
            await message.reply(
                text=f"Документ {document.file_name} уже есть в базе: #{", #".join(map(str, err.similar_resumes))}.\n"
                     f"Удалите документ вручную, если это необходимо. ",
            )
        except Exception as err:
            await message.reply(
                text=f"Документ {document.file_name} не загрузился, попробуйте ещё раз",
            )
            logging.error(err)
            traceback.print_exc()
    except IncorrectDocument:
        pass


def is_document_correct(
        document: Document,
) -> bool:
    if document.file_name is None:
        return False

    document_name: str = document.file_name
    document_size = document.file_size
    return is_format_available(document_name) and is_size_correct(document_size)


def is_format_available(
        name: str | None,
) -> bool:
    return (name is not None) and (name.split(".")[-1:][0] == "pdf" or name.split(".")[-1:][0] == "docx")


def is_size_correct(
        size: int | None,
) -> bool:
    return (size is not None) and (size < 20 * 1024 * 1024)
