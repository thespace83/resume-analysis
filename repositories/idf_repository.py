import aiomysql


class IDFRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool = pool

    async def update_tabel(
            self,
    ) -> None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    BEGIN;

                    TRUNCATE idf;
                    INSERT INTO idf (idf.term, idf.idf)
                    SELECT DISTINCT terms.term, 0
                    FROM terms;
                    
                    UPDATE idf i
                        JOIN (SELECT t.term, COUNT(*) as df
                              FROM terms t
                              WHERE t.resume_id != 0
                              GROUP BY t.term) d ON d.term = i.term
                        CROSS JOIN (SELECT COUNT(DISTINCT resume_id) AS n_docs
                                    FROM terms) n
                    SET i.idf = ln(n_docs / df);
                    
                    
                    
                    select *
                    from idf;
                    
                    COMMIT;
                    """, (),
                )
