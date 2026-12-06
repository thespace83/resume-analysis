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
            terms: dict[str, int],
    ) -> None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                for term, terms_count in terms.items():
                    await cursor.execute(
                        """
                        INSERT INTO `resume-analysis`.`terms` (`resume_id`, `term`, `terms_count`)
                        VALUES (%s, %s, %s);
                        """, (resume_id, term, terms_count),
                    )
