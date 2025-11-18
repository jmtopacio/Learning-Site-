from pages import models as page_models


class UserProfileAdminProxy(page_models.UserProfile):
    class Meta:
        proxy = True
        verbose_name = "User Profile"
        verbose_name_plural = "Users · Profiles"


