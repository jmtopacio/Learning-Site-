import re
from urllib.parse import parse_qs, urlencode, urlparse
from django.contrib.auth.models import User
from django.db import models


# ========================================================================
# CONTACT MESSAGES
# ========================================================================

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    date_sent = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Contact Message"
        verbose_name_plural = "4. User Management - Contact Messages"
        ordering = ['-date_sent']

    def __str__(self):
        return f"{self.name} <{self.email}> - {self.date_sent:%Y-%m-%d %H:%M}"


# ========================================================================
# USER PROFILE
# ========================================================================

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    favorite_cookie = models.CharField(max_length=100, blank=True)
    interests = models.TextField(
        max_length=300,
        blank=True,
        help_text="Tell us about your interests in sustainable living and traditional crafts"
    )
    quiz_score = models.IntegerField(default=0)
    minigame_score = models.IntegerField(default=0)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "4. User Management - User Profiles"

    def __str__(self):
        return f"{self.user.username}'s Profile"


# ========================================================================
# CONTENT
# ========================================================================

class Content(models.Model):
    CONTENT_SECTIONS = [
        ('lessons', 'Lessons Page'),
        ('general', 'General'),
    ]

    title = models.CharField(max_length=200)
    body = models.TextField()
    section = models.CharField(
        max_length=50,
        choices=CONTENT_SECTIONS,
        default='general'
    )
    date_created = models.DateTimeField(auto_now_add=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Content"
        verbose_name_plural = "2. Gallery - Content"
        ordering = ['section', 'order', '-date_created']

    def __str__(self):
        return f"{self.get_section_display()} - {self.title}"


# ========================================================================
# QUIZ SYSTEM
# ========================================================================

class Quiz(models.Model):
    title = models.CharField(max_length=200, default='Untitled Quiz')
    description = models.TextField(blank=True)
    content = models.ForeignKey(
        'Content',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='quizzes'
    )
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced')
        ],
        default='beginner'
    )
    time_limit = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "1. Quiz System - Quizzes"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_total_questions(self):
        return self.questions.count()

    def get_max_score(self):
        return self.questions.aggregate(models.Sum('points'))['points__sum'] or 0


class Question(models.Model):
    QUESTION_TYPES = [
        ('multiple_choice', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('text', 'Text Input'),
    ]

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='multiple_choice')
    points = models.PositiveIntegerField(default=1)
    explanation = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Question"
        verbose_name_plural = "1. Quiz System - Questions"
        ordering = ['order']

    def __str__(self):
        return f"{self.quiz.title} - {self.text[:50]}..."


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Choice"
        verbose_name_plural = "1. Quiz System - Choices"

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    score = models.PositiveIntegerField()
    max_score = models.PositiveIntegerField()
    time_taken = models.DurationField()
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "1. Quiz System - Quiz Attempts"
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}"

    def percentage_score(self):
        if self.max_score:
            return round((self.score / self.max_score) * 100, 1)
        return 0


class UserAnswer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE, null=True, blank=True)
    text_answer = models.TextField(blank=True)
    is_correct = models.BooleanField()

    class Meta:
        verbose_name = "User Answer"
        verbose_name_plural = "1. Quiz System - User Answers"

    def __str__(self):
        return f"{self.attempt.user.username} - {self.question.text[:30]}..."


# ========================================================================
# SLIDESHOW
# ========================================================================

class Slideshow(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    auto_advance = models.BooleanField(default=False)
    slide_duration = models.PositiveIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Slideshow"
        verbose_name_plural = "2. Gallery - Slideshows"

    def __str__(self):
        return self.title


class Slide(models.Model):
    slideshow = models.ForeignKey(Slideshow, on_delete=models.CASCADE, related_name='slides')
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='slideshow_images/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    transition_effect = models.CharField(
        max_length=20,
        choices=[('fade', 'Fade'), ('slide', 'Slide'), ('zoom', 'Zoom')],
        default='fade'
    )

    class Meta:
        verbose_name = "Slide"
        verbose_name_plural = "2. Gallery - Slides"
        ordering = ['order']

    def __str__(self):
        return f"{self.slideshow.title} - Slide {self.order}"


# ========================================================================
# VIDEO SYSTEM
# ========================================================================

class Video(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video_file = models.FileField(upload_to='videos/', blank=True, null=True)
    video_url = models.URLField(blank=True)
    thumbnail = models.ImageField(upload_to='video_thumbnails/', blank=True, null=True)
    duration = models.DurationField(null=True, blank=True)
    category = models.CharField(max_length=100, blank=True)
    tags = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Video"
        verbose_name_plural = "2. Gallery - Videos"

    def __str__(self):
        return self.title

    def increment_view_count(self):
        self.view_count += 1
        self.save(update_fields=['view_count'])

    def get_embed_url(self):
        """Return an embeddable URL for known video providers."""
        if not self.video_url:
            return ''

        parsed = urlparse(self.video_url.strip())
        hostname = (parsed.hostname or '').lower()
        path = parsed.path or ''
        query_params = parse_qs(parsed.query)

        def build_query(extra_keys=None):
            allowed = {
                'start', 'end', 't', 'list', 'loop', 'playlist',
                'controls', 'autoplay', 'mute', 'si', 'pp'
            }
            if extra_keys:
                allowed.update(extra_keys)
            params = {k: query_params[k][0] for k in allowed if k in query_params}
            return f"?{urlencode(params)}" if params else ''

        def sanitize(video_id):
            return re.sub(r'[^A-Za-z0-9_-]', '', video_id or '')

        if not hostname:
            return ''

        youtube_hosts = (
            'youtube.com',
            'm.youtube.com',
            'music.youtube.com',
            'youtube-nocookie.com',
        )
        if any(host in hostname for host in youtube_hosts) or 'youtu.be' in hostname:
            video_id = ''
            path_segments = [segment for segment in path.split('/') if segment]

            if 'youtu.be' in hostname:
                video_id = path_segments[0] if path_segments else ''
            else:
                video_id = query_params.get('v', [''])[0]
                if not video_id and path_segments:
                    # Handle /shorts/<id>, /embed/<id>, /live/<id>, /v/<id>, etc.
                    slug_map = {'shorts', 'embed', 'live', 'watch', 'v'}
                    if path_segments[0] in slug_map and len(path_segments) > 1:
                        video_id = path_segments[1]
                    else:
                        video_id = path_segments[-1]

            video_id = sanitize(video_id)
            if video_id:
                return f"https://www.youtube.com/embed/{video_id}{build_query()}"
            return ''

        if 'vimeo.com' in hostname:
            video_id = path.strip('/')
            return f"https://player.vimeo.com/video/{video_id}" if video_id else ''

        if 'drive.google.com' in hostname:
            match = re.search(r'/file/d/([^/]+)', path)
            if match:
                return f"https://drive.google.com/file/d/{match.group(1)}/preview"

        if 'loom.com' in hostname:
            match = re.search(r'/share/([^/]+)', path)
            if match:
                return f"https://www.loom.com/embed/{match.group(1)}"

        return ''


class VideoProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE)
    progress_seconds = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    last_watched = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Video Progress"
        verbose_name_plural = "2. Gallery - Video Progress"
        unique_together = ['user', 'video']

    def __str__(self):
        return f"{self.user.username} - {self.video.title}"


# ========================================================================
# MINASA PRODUCTS
# ========================================================================

class MinasaProduct(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='minasa_products/', blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)
    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Minasa Product"
        verbose_name_plural = "3. Minasa Products"

    def __str__(self):
        return self.name


# ========================================================================
# GAME SYSTEM (FINAL FIXED VERSION)
# ========================================================================

class GameLevel(models.Model):
    difficulty = models.CharField(max_length=50, unique=True)
    grid_size = models.PositiveIntegerField(default=8)

    class Meta:
        verbose_name = "Game Level"
        verbose_name_plural = "3. Game Levels"

    def __str__(self):
        return f"{self.difficulty} (Grid {self.grid_size})"


class GameWord(models.Model):
    level = models.ForeignKey(GameLevel, on_delete=models.CASCADE, related_name='words')
    word = models.CharField(max_length=50)

    class Meta:
        verbose_name = "Game Word"
        verbose_name_plural = "3. Game Words"

    def __str__(self):
        return f"{self.level.difficulty} - {self.word}"


class GameAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='game_attempts')
    level = models.ForeignKey(GameLevel, on_delete=models.CASCADE, related_name='attempts')
    time_taken = models.DurationField()
    points = models.IntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Game Attempt"
        verbose_name_plural = "3. Game Attempts"
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.user.username} - {self.level.difficulty}"


