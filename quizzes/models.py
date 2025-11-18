from pages import models as page_models


class QuizAdminProxy(page_models.Quiz):
    class Meta:
        proxy = True
        verbose_name = "Quiz"
        verbose_name_plural = "Quiz · Quizzes"


class QuestionAdminProxy(page_models.Question):
    class Meta:
        proxy = True
        verbose_name = "Question"
        verbose_name_plural = "Quiz · Questions"


class ChoiceAdminProxy(page_models.Choice):
    class Meta:
        proxy = True
        verbose_name = "Choice"
        verbose_name_plural = "Quiz · Choices"


class QuizAttemptAdminProxy(page_models.QuizAttempt):
    class Meta:
        proxy = True
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "Quiz · Attempts"


class UserAnswerAdminProxy(page_models.UserAnswer):
    class Meta:
        proxy = True
        verbose_name = "User Answer"
        verbose_name_plural = "Quiz · Answers"


