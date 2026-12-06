from typing import Optional

import aiomysql

from models.resume import Resume
from repositories.resumes_repository import ResumesRepository


class DataBaseRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool: aiomysql.Pool = pool
        self.resumes_repository: ResumesRepository = ResumesRepository(pool)

    async def create_resume(
            self,
            resume: Resume,
    ) -> int:
        return await self.resumes_repository.create_resume(resume)

    async def get_count_of_resumes(
            self,
            filters: Optional[Resume] = None,
            targets: Optional[list[int]] = None,
    ) -> int:
        return await self.resumes_repository.get_count_of_resumes(filters, targets)
