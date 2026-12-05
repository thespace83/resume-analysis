from typing import Optional

import aiomysql


class KnowledgeOfLanguagesRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool = pool

    async def write(
            self,
            resume_id: int,
            knowledge_of_languages: Optional[list[dict[str, str]]],
    ) -> None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                if knowledge_of_languages is not None:
                    for knowledge in knowledge_of_languages:
                        await cursor.execute(
                            "INSERT INTO `knowledge-of-languages` (`id`, `language`, `level`) " +
                            "VALUES (%s, %s, %s)",
                            (resume_id, knowledge['language'], knowledge['level']),
                        )
