import logging
from typing import Optional

import aiomysql

from models.resume import Resume
from repositories.knowledge_of_languages_repository import KnowledgeOfLanguagesRepository


def _get_where_clause(
        filters: Optional[Resume] = None,
        targets: Optional[list[int]] = None,
) -> tuple[str, list]:
    if filters is None:
        filters: Resume = Resume.get_empty_resume()
    if targets is None:
        targets = []

    targets_query = ""
    if len(targets) > 0:
        targets_query = f"resumes.id = " + " OR resumes.id = ".join(map(str, targets))

    query_filters = []
    query_params = []

    integer_fields = {
        "age": filters.age,
        "experience": filters.experience,
    }
    for column, value in integer_fields.items():
        if value is not None:
            query_filters.append(f"{column} = %s")
            query_params.append(value)

    exact_fields = {
        "gender": filters.gender,
        "own_car": filters.own_car,
    }
    for column, value in exact_fields.items():
        if value is not None:
            query_filters.append(f"{column} = %s")
            query_params.append(value)

    like_fields = {
        "name": filters.name,
        "profession": filters.profession,
        "info": filters.info,
        "education": filters.education,
        "region": filters.region,
        "type_of_employment": filters.type_of_employment,
        "citizenship": filters.citizenship,
        "driving_license_category": filters.driving_license_category,
    }
    for column, value in like_fields.items():
        if value is not None:
            query_filters.append(f"`resumes`.{column} LIKE %s")
            query_params.append(f"%{value}%")

    if filters.knowledge_of_languages is not None:
        for knowledge in filters.knowledge_of_languages:
            query_filters.append(f"`knowledge_of_languages`.`language` = %s")
            query_params.append(f"{knowledge["language"]}")
            query_filters.append(f"`knowledge_of_languages`.`level` = %s")
            query_params.append(f"{knowledge["level"]}")

    if targets or query_filters:
        query: str = "WHERE "
        if targets:
            query += f"({targets_query})"
            if query_filters:
                query += " AND "
        if query_filters:
            query += " AND ".join(query_filters)

        if filters.knowledge_of_languages is not None:
            query = "JOIN `knowledge_of_languages` USING(id) " + query
        return query, query_params
    return "", []


def _search_resumes(
        filters: Optional[Resume] = None,
        targets: Optional[list[int]] = None,
        limit: int = 20,
        offset: int = 0,
):
    where_clause, params = _get_where_clause(filters, targets)
    query = f"""
        SELECT resumes.*
        FROM resumes
        {where_clause}
        ORDER BY id
        LIMIT %s OFFSET %s
    """

    params.extend([limit, offset])
    return query, params


def _search_count_of_resumes(
        filters: Optional[Resume] = None,
        targets: Optional[list[int]] = None,
):
    where_clause, params = _get_where_clause(filters, targets)

    query = f"""
        SELECT COUNT(*)
        FROM resumes
        {where_clause}
    """
    return query, params


class ResumesRepository:
    def __init__(
            self,
            pool: aiomysql.Pool,
    ):
        self.pool = pool
        self.knowledge_of_languages_repository = KnowledgeOfLanguagesRepository(pool)

    async def create_resume(
            self,
            resume: Resume,
    ) -> int:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    "INSERT INTO resumes (`document_url`, `name`, `age`, `gender`, `education`, `region`, `profession`, `experience`, `type_of_employment`, `info`, `driving_license_category`, `own_car`, `citizenship`, `context`) " +
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (resume.document_url, resume.name, resume.age, resume.gender, resume.education, resume.region,
                     resume.profession, resume.experience, resume.type_of_employment, resume.info,
                     resume.driving_license_category, resume.own_car, resume.citizenship, resume.context),
                )
                resume_id = cursor.lastrowid

                await self.knowledge_of_languages_repository.write(resume_id, resume.knowledge_of_languages)
                await self.write_similar_resumes(resume_id, resume.context)

                return resume_id

    async def write_similar_resumes(
            self,
            resume_id: int,
            context: str,
    ):
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    SELECT r.id
                    FROM resumes AS r
                             CROSS JOIN (SELECT MAX(MATCH (context) AGAINST("%s")) AS max_relevance
                                         FROM resumes) AS max_rel
                    WHERE MATCH (r.context) AGAINST("%s") >= 0.9 * max_rel.max_relevance
                      AND r.id != %s
                      AND max_rel.max_relevance
                        > 0;
                    """, (context, context, resume_id))

                rows = await cursor.fetchall()
                for number in [row[0] for row in rows]:
                    await cursor.execute(
                        "INSERT INTO `similar_resumes` (`id`, `similar`) " +
                        "VALUES (%s, %s)",
                        (resume_id, number),
                    )

    async def get_count_of_resumes(
            self,
            filters: Optional[Resume],
            targets: Optional[list[int]] = None,
    ) -> int:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                query, params = _search_count_of_resumes(filters, targets)
                await cursor.execute(query, params)
                row = await cursor.fetchone()
                return row[0]

    async def get_resumes(
            self,
            limit: int,
            offset: int,
            filters: Optional[Resume] = None,
            targets: Optional[list[int]] = None,
    ) -> dict[int, Resume]:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                query, params = _search_resumes(filters, targets, limit, offset)
                await cursor.execute(query, params)
                rows = await cursor.fetchall()
                resumes = {}
                for row in rows:
                    resumes[row[0]] = Resume(
                        document_url=row[1],
                        name=row[2],
                        age=row[3],
                        gender=row[4],
                        education=row[5],
                        region=row[6],
                        profession=row[7],
                        experience=row[8],
                        type_of_employment=row[9],
                        info=row[10],
                        knowledge_of_languages=None,
                        driving_license_category=row[11],
                        own_car=row[12],
                        citizenship=row[13],
                        context=row[14],
                    )
                return resumes

    async def get_resume(
            self,
            number: int,
    ) -> Resume | None:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    SELECT *
                    FROM resumes
                    WHERE id = %s;
                    """,
                    (number,),
                )
                rows = await cursor.fetchall()
                if len(rows) == 0:
                    return None
                row = rows[0]

                resume = Resume(
                    document_url=row[1],
                    name=row[2],
                    age=row[3],
                    gender=row[4],
                    education=row[5],
                    region=row[6],
                    profession=row[7],
                    experience=row[8],
                    type_of_employment=row[9],
                    info=row[10],
                    knowledge_of_languages=None,
                    driving_license_category=row[11],
                    own_car=row[12],
                    citizenship=row[13],
                    context=row[14],
                )

                await cursor.execute(
                    """
                    SELECT *
                    FROM `knowledge_of_languages`
                    WHERE id = %s;
                    """,
                    (number,),
                )

                rows = await cursor.fetchall()
                knowledge_of_languages = []
                for row in rows:
                    knowledge_of_languages.append({
                        "language": row[1],
                        "level": row[2]
                    })
                resume.knowledge_of_languages = knowledge_of_languages

                return resume

    async def get_similar_resumes(
            self,
            resume_id: int,
    ) -> list[int]:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                similar = []
                await cursor.execute(
                    """
                    SELECT `resume-analysis`.similar_resumes.similar
                    FROM `resume-analysis`.similar_resumes
                    WHERE `resume-analysis`.similar_resumes.id = %s;
                    """,
                    (resume_id,),
                )
                similar += [row[0] for row in await cursor.fetchall()]
                await cursor.execute(
                    """
                    SELECT `resume-analysis`.similar_resumes.id
                    FROM `resume-analysis`.similar_resumes
                    WHERE `resume-analysis`.similar_resumes.similar = %s;
                    """,
                    (resume_id,),
                )
                similar += [row[0] for row in await cursor.fetchall()]

                return similar

    async def find_similar_resumes(
            self,
            target: Optional[int] = None,
    ) -> list[int]:
        if target is None:
            target = 0
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    SELECT r.id
                    FROM resumes r
                    WHERE r.id != %s
                      AND (SELECT (SUM(sub1.tf_idf * sub2.tf_idf) / (SELECT SQRT(SUM(tf_idf * tf_idf)) as lenght
                                                                     FROM (SELECT i.term,
                                                                                  COALESCE((i.idf * (SELECT t.tf
                                                                                                     FROM terms t
                                                                                                     WHERE t.term = i.term
                                                                                                       AND t.resume_id = %s)),
                                                                                           0) as tf_idf
                                                                           FROM idf i) as sub) /
                                   (SELECT SQRT(SUM(tf_idf * tf_idf)) as lenght
                                    FROM (SELECT i.term,
                                                 COALESCE((i.idf *
                                                           (SELECT t.tf FROM terms t WHERE t.term = i.term AND t.resume_id = r.id)),
                                                          0) as tf_idf
                                          FROM idf i) as sub)) as reult
                           FROM (SELECT i.term,
                                        COALESCE((i.idf * (SELECT t.tf FROM terms t WHERE t.term = i.term AND t.resume_id = %s)),
                                                 0) as tf_idf
                                 FROM idf i) as sub1,
                                (SELECT i.term,
                                        COALESCE((i.idf * (SELECT t.tf FROM terms t WHERE t.term = i.term AND t.resume_id = r.id)),
                                                 0) as tf_idf
                                 FROM idf i) as sub2
                           WHERE sub1.term = sub2.term) > 0.5
                    """, (target, target, target))
                rows = await cursor.fetchall()
                return [row[0] for row in rows]

    async def get_document_id(
            self,
            number: int,
    ) -> str:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    SELECT document_url
                    FROM resumes
                    WHERE id = %s;
                    """,
                    (number,),
                )
                row = await cursor.fetchall()
                return row[0][0]

    async def delete(
            self,
            resume_id,
    ) -> bool:
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    """
                    DELETE
                    FROM resumes
                    WHERE id = %s
                    """,
                    (resume_id,),
                )
                await cursor.execute(
                    """
                    DELETE
                    FROM similar_resumes
                    WHERE id = %s
                       OR similar = %s
                    """,
                    (resume_id, resume_id),
                )
                return cursor.rowcount > 0
