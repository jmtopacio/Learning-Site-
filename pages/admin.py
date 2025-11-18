from django.contrib import admin

from .models import (
    ContactMessage, UserProfile, Content, Quiz, Question, Choice, 
    QuizAttempt, UserAnswer, Slideshow, Slide, Video, VideoProgress, 
    MinasaProduct, GameLevel, GameWord, GameAttempt
)

admin.site.site_header = "Rooted in Knowledge Administration"
admin.site.site_title = "Rooted in Knowledge Admin"
admin.site.index_title = "Welcome to the Administration Panel"


# ============================================================================
# USER MANAGEMENT
# ============================================================================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'location', 'phone_number', 'birth_date', 'quiz_score', 'minigame_score')
    list_filter = ('birth_date', 'location')
    search_fields = ('user__username', 'user__email', 'location', 'bio')
    readonly_fields = ('user',)


# ============================================================================
# CONTACT & COMMUNICATION
# ============================================================================

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'date_sent')
    list_filter = ('date_sent',)
    search_fields = ('name', 'email', 'message')
    readonly_fields = ('date_sent',)
    date_hierarchy = 'date_sent'


# ============================================================================
# CONTENT MANAGEMENT
# ============================================================================

class QuizInline(admin.TabularInline):
    model = Quiz
    extra = 1
    fields = ('title', 'difficulty_level', 'is_active')
    show_change_link = True


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'section', 'order', 'quiz_count', 'date_created')
    list_filter = ('section', 'date_created')
    search_fields = ('title', 'body')
    list_editable = ('order',)
    readonly_fields = ('date_created',)
    date_hierarchy = 'date_created'
    inlines = [QuizInline]

    fieldsets = (
        ('Content Information', {
            'fields': ('title', 'body', 'section', 'order')
        }),
        ('Timestamps', {
            'fields': ('date_created',),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        
        # Auto-create quiz only on first content creation
        if not change and not obj.quizzes.exists():
            Quiz.objects.create(
                title=f"{obj.title} Quiz",
                description=f"Test your knowledge about {obj.title}.",
                content=obj,
                difficulty_level='beginner',
                time_limit=10,
                is_active=True
            )
    
    def quiz_count(self, obj):
        count = obj.quizzes.filter(is_active=True).count()
        return count if count > 0 else '-'
    quiz_count.short_description = 'Quizzes'


# ============================================================================
# QUIZ SYSTEM
# ============================================================================

class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ('text', 'question_type', 'points', 'order', 'explanation')
    ordering = ('order',)


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4
    max_num = 10
    ordering = ('id',)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'content', 'difficulty_level', 'time_limit', 'is_active', 'created_at')
    list_filter = ('content', 'difficulty_level', 'is_active', 'created_at')
    search_fields = ('title', 'description', 'content__title')
    list_editable = ('is_active',)
    inlines = [QuestionInline]
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'content', 'difficulty_level')
        }),
        ('Settings', {
            'fields': ('time_limit', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('quiz', 'text', 'question_type', 'points', 'order')
    list_filter = ('question_type', 'quiz')
    search_fields = ('text', 'quiz__title')
    list_editable = ('order',)
    inlines = [ChoiceInline]
    ordering = ('quiz', 'order')


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('question', 'text', 'is_correct')
    list_filter = ('is_correct', 'question__quiz')
    search_fields = ('text', 'question__text')
    ordering = ('question', 'id')


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'max_score', 'percentage_score', 'completed_at')
    list_filter = ('quiz', 'completed_at')
    search_fields = ('user__username', 'quiz__title')
    readonly_fields = ('user', 'quiz', 'score', 'max_score', 'time_taken', 'completed_at')
    date_hierarchy = 'completed_at'
    ordering = ('-completed_at',)

    def percentage_score(self, obj):
        return f"{obj.percentage_score()}%"
    percentage_score.short_description = 'Score %'


@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'selected_choice', 'is_correct')
    list_filter = ('is_correct', 'attempt__quiz')
    search_fields = ('attempt__user__username', 'question__text')
    readonly_fields = ('attempt', 'question', 'selected_choice', 'text_answer', 'is_correct')
    ordering = ('attempt', 'question')


# ============================================================================
# INTERACTIVE MEDIA
# ============================================================================

class SlideInline(admin.TabularInline):
    model = Slide
    extra = 3
    fields = ('title', 'content', 'image', 'order', 'transition_effect')
    ordering = ('order',)


@admin.register(Slideshow)
class SlideshowAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'auto_advance', 'is_active', 'created_at')
    list_filter = ('category', 'auto_advance', 'is_active', 'created_at')
    search_fields = ('title', 'description', 'category')
    list_editable = ('is_active',)
    inlines = [SlideInline]
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_active', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('title', 'description', 'tags')
    list_editable = ('is_active',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'category', 'tags')
        }),
        ('Media', {
            'fields': ('video_file', 'video_url', 'thumbnail', 'duration')
        }),
        ('Settings', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(VideoProgress)
class VideoProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'video', 'progress_seconds', 'completed', 'last_watched')
    list_filter = ('completed', 'video', 'last_watched')
    search_fields = ('user__username', 'video__title')
    readonly_fields = ('user', 'video', 'last_watched')
    date_hierarchy = 'last_watched'
    ordering = ('-last_watched',)


@admin.register(MinasaProduct)
class MinasaProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'is_available', 'stock', 'date_added')
    list_filter = ('is_available', 'date_added')
    search_fields = ('name', 'description')
    list_editable = ('is_available', 'stock')
    readonly_fields = ('date_added',)
    date_hierarchy = 'date_added'


# ============================================================================
# GAME SYSTEM (FINAL FIXED VERSION)
# ============================================================================

class GameWordInline(admin.TabularInline):
    model = GameWord
    extra = 6
    max_num = 6


@admin.register(GameLevel)
class GameLevelAdmin(admin.ModelAdmin):
    list_display = ('difficulty', 'grid_size')
    list_filter = ('difficulty',)
    search_fields = ('difficulty',)
    inlines = [GameWordInline]
    ordering = ('difficulty',)


@admin.register(GameAttempt)
class GameAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'level', 'points', 'time_taken', 'completed_at')
    list_filter = ('level', 'completed_at')
    search_fields = ('user__username', 'level__difficulty')
    readonly_fields = ('completed_at',)
    ordering = ('-completed_at',)


