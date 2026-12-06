import aiomysql


class ResumeTermsRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool = pool

    async def apply_tokenization(
            self,
            resume_id: int,
            terms: dict[str, int],
    ) -> None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                for term, term_count in terms.items():
                    await cursor.execute(
                        """
                        INSERT INTO `resume-analysis`.`resume_terms` (`resume_id`, `term`, `term_count`)
                        VALUES (%s, %s, %s);
                        """, (resume_id, term, term_count),
                    )
