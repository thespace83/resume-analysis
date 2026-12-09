import logging

import aiomysql


class TermsRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool = pool

    async def write(
            self,
            resume_id: int,
            terms: dict[str, float | int],
    ) -> None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                logging.debug(f"Terms: {terms}")
                for term, terms_count in terms.items():
                    tf: float | int = terms_count / len(terms)
                    await cursor.execute(
                        """
                        INSERT INTO `terms` (`resume_id`, `term`, `terms_count`, `tf`)
                        VALUES (%s, %s, %s, %s);
                        """, (resume_id, term, terms_count, tf),
                    )

    async def clear(
            self,
            resume_id: int,
    ) -> None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    DELETE
                    FROM terms t
                    WHERE t.resume_id = %s;
                    """, (resume_id,),
                )
