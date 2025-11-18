from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("lessons/", views.lessons, name="lessons"),
    path("about/", views.lessons, name="about"),  # Keep for backward compatibility
    path("contact/", views.contact, name="contact"),
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup, name="signup"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile, name="profile"),

    # Custom admin area
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-accounts/", views.admin_accounts, name="admin_accounts"),
    path("admin-users/", views.user_management, name="user_management"),
    path("admin-content/", views.admin_content_manager, name="admin_content_manager"),
    path("admin-slideshows/new/", views.admin_slideshow_editor, name="admin_slideshow_create"),
    path("admin-slideshows/<int:slideshow_id>/edit/", views.admin_slideshow_editor, name="admin_slideshow_edit"),
    path("admin-performance/", views.performance_analytics, name="performance_analytics"),
    path("admin-settings/", views.admin_settings, name="admin_settings"),
    
    # Interactive Media URLs
    path("interactive/", views.interactive_media_home, name="interactive_media_home"),
    
    # Content Manager
    path("content-manager/", views.content_manager, name="content_manager"),
    
    # Quiz URLs
    path("quizzes/", views.quiz_list, name="quiz_list"),
    path("quiz/<int:quiz_id>/take/", views.take_quiz, name="take_quiz"),
    path("quiz/result/<int:attempt_id>/", views.quiz_result, name="quiz_result"),
    
    # Slideshow URLs
    path("slideshows/", views.slideshow_list, name="slideshow_list"),
    path("slideshow/<int:slideshow_id>/", views.slideshow_view, name="slideshow_view"),
    
    # Video URLs
    path("videos/", views.video_list, name="video_list"),
    path("video/<int:video_id>/", views.video_watch, name="video_watch"),
    path("api/video/progress/", views.update_video_progress, name="update_video_progress"),

    # Mini-Game URL
    path("mini-game/", views.crossword_view, name="mini_game"),
    path("mini-game/save-score/", views.record_minigame_score, name="mini_game_save_score"),
]
