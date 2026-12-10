import logging
from typing import Optional

import aiomysql

from models.resume import Resume
from repositories.idf_repository import IDFRepository
from repositories.resumes_repository import ResumesRepository
from repositories.terms_repository import TermsRepository
from utils.tokenization import tokenization


class DataBaseRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool: aiomysql.Pool = pool
        self.resumes_repository: ResumesRepository = ResumesRepository(pool)
        self.terms_repository: TermsRepository = TermsRepository(pool)
        self.idf_repository: IDFRepository = IDFRepository(pool)

    async def create_resume(
            self,
            resume: Resume,
    ) -> int:
        logging.debug("Executed data_base_repository.create_resume "
                      "function with parameters: "
                      "resume: %r",
                      resume)
        resume_id = await self.resumes_repository.create_resume(resume)
        await self.terms_repository.write(resume_id, tokenization(resume.context))
        await self.idf_repository.update_tabel()
        return resume_id

    async def write_closed_document_terms(
            self,
            context: str,
    ) -> None:
        logging.debug("Executed data_base_repository.write_closed_document_terms "
                      "function with parameters: "
                      "context: %r",
                      context)
        await self.terms_repository.clear(0)
        await self.terms_repository.write(0, tokenization(context))

    async def get_count_of_resumes(
            self,
            filters: Optional[Resume] = None,
            targets: Optional[list[int]] = None,
    ) -> int:
        logging.debug("Executed data_base_repository.get_count_of_resumes "
                      "function with parameters: "
                      "filters: %r "
                      "targets: %r",
                      filters, targets)
        return await self.resumes_repository.get_count_of_resumes(filters, targets)

    async def get_resumes(
            self,
            limit: int,
            offset: int,
            filters: Optional[Resume] = None,
            targets: Optional[list[int]] = None,
    ) -> dict[int, Resume]:
        logging.debug("Executed data_base_repository.get_resumes "
                      "function with parameters: "
                      "limit: %r "
                      "offset: %r "
                      "filters: %r "
                      "targets: %r",
                      limit, offset, filters, targets)
        return await self.resumes_repository.get_resumes(limit, offset, filters, targets)

    async def get_resume(
            self,
            resume_id: int,
    ) -> Resume | None:
        logging.debug("Executed data_base_repository.get_resume "
                      "function with parameters: "
                      "resume_id: %r",
                      resume_id)
        return await self.resumes_repository.get_resume(resume_id)

    async def get_similar_resumes(
            self,
            resume_id: int,
    ) -> list[int]:
        logging.debug("Executed data_base_repository.get_similar_resumes "
                      "function with parameters: "
                      "resume_id: %r",
                      resume_id)
        return await self.resumes_repository.get_similar_resumes(resume_id)

    async def find_similar_resumes(
            self,
            target: Optional[int] = None,
    ) -> list[int]:
        logging.debug("Executed data_base_repository.find_similar_resumes "
                      "function with parameters: "
                      "target: %r",
                      target)
        return await self.resumes_repository.find_similar_resumes(target)

    async def delete(
            self,
            resume_id,
    ) -> bool:
        logging.debug("Executed data_base_repository.delete "
                      "function with parameters: "
                      "resume_id: %r",
                      resume_id)
        return await self.resumes_repository.delete(resume_id)
