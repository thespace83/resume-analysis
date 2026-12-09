class ResumeExists(Exception):
    def __init__(
            self,
            similar_resumes: list[int],
    ):
        self.similar_resumes: list[int] = similar_resumes
