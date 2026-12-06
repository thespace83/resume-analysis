from typing import Optional

import aiomysql

from models.resume import Resume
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

    async def create_resume(
            self,
            resume: Resume,
    ) -> int:
        resume_id = await self.resumes_repository.create_resume(resume)
        await self.terms_repository.write(resume_id, tokenization(resume.context))
        return resume_id

    async def get_count_of_resumes(
            self,
            filters: Optional[Resume] = None,
            targets: Optional[list[int]] = None,
    ) -> int:
        return await self.resumes_repository.get_count_of_resumes(filters, targets)

    async def write_terms(
            self,
            resume_id: int,
            terms: dict[str, int],
    ) -> None:
        await self.terms_repository.write(resume_id, terms)
