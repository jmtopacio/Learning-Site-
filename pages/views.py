from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout, login, authenticate, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import never_cache
from django.core.exceptions import ValidationError
from django.core.serializers.json import DjangoJSONEncoder
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count, Max, Value, F, FloatField, Case, When
from django.db.models.functions import Coalesce
from datetime import timedelta
import json

from .forms import (
    ContactForm, UserUpdateForm, ProfileUpdateForm, CustomUserCreationForm,
    QuizForm, QuizCreationForm, SlideshowForm, SlideFormSet, VideoForm, VideoProgressForm,
    ContentQuickAddForm, QuestionQuickForm
)
from .models import (
    UserProfile, Quiz, Question, Choice, QuizAttempt, UserAnswer,
    Slideshow, Slide, Video, VideoProgress, Content, MinasaProduct,
    GameLevel, GameAttempt
)
from django.contrib.auth.models import User




def home(request):
    products = MinasaProduct.objects.filter(is_available=True).order_by('-date_added')
    return render(request, "home.html", {
        'products': products,
    })


def lessons(request):
    # Get content for the lessons page with related quizzes
    lessons_content = Content.objects.filter(section='lessons').prefetch_related('quizzes').order_by('order', '-date_created')
    
    # Get lesson-specific quizzes for the lessons page (fallback to title search if not linked)
    lesson_quizzes = {
        'festival_history': Quiz.objects.filter(title__icontains="Festival History", is_active=True).first(),
        'cookies_crafts': Quiz.objects.filter(title__icontains="Traditional Minasa Cookies", is_active=True).first(),
        'activities_sustainability': Quiz.objects.filter(title__icontains="Festival Activities", is_active=True).first(),
    }
    
    context = {
        'lessons_content': lessons_content,
        'about_content': lessons_content,  # Keep for backward compatibility with template
        'lesson_quizzes': lesson_quizzes
    }
    return render(request, "lessons.html", context)


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Your message has been sent successfully!")
            return redirect('contact')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ContactForm()
    return render(request, "contact.html", {'form': form})




@never_cache
@csrf_protect
def login_view(request):
    """
    Handles login for both admin and regular users.
    Admins are identified by is_staff and is_superuser flags.
    """
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password').strip()

        # ✅ Authenticate user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # ✅ Check if user is blocked (extra safety, though authenticate already blocks inactive users)
            if not user.is_active:
                messages.error(request, "🚫 Your account is blocked by admin.")
                return redirect('login')

            # ✅ Login the user
            login(request, user)

            # ✅ Login successful
            messages.success(request, f"✅ Welcome back, {user.username}!")

            # 🔐 Redirect super admins straight into the custom admin area
            if user.is_superuser:
                return redirect('admin_dashboard')

            return redirect('profile')
        else:
            blocked_user = User.objects.filter(username__iexact=username).first()
            if blocked_user and not blocked_user.is_active and blocked_user.check_password(password):
                messages.error(request, "🚫 Your account is blocked by admin.")
            else:
                messages.error(request, "❌ Invalid username or password.")
            return redirect('login')
    else:
        form = AuthenticationForm()

    return render(request, "registration/login.html", {'form': form})



def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Account created successfully! You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


def logout_view(request):
    logout(request)
    request.session.flush()
    messages.success(request, "✅ You have been logged out successfully!")
    return redirect('home')




@login_required
def profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        clear_picture = request.POST.get('clear_picture') == 'true'

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_instance = profile_form.save()
            if clear_picture and profile_instance.profile_picture:
                profile_instance.profile_picture.delete(save=True)
                messages.success(request, '✅ Profile picture removed successfully!')
            else:
                messages.success(request, '✅ Your profile has been updated successfully!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


def _user_is_admin(user):
    return user.is_staff or user.is_superuser


def _admin_access_guard(request):
    if not _user_is_admin(request.user):
        messages.error(request, "You do not have permission to access the admin panel.")
        return redirect('home')
    return None


def _get_admin_base_context(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    full_name = (request.user.get_full_name() or '').strip()
    return {
        'profile': profile,
        'admin_username': full_name or request.user.username,
    }


def _serialize_quiz_questions(quiz):
    questions_payload = []
    for question in quiz.questions.all().order_by('order', 'id'):
        questions_payload.append({
            'id': question.id,
            'text': question.text,
            'question_type': question.question_type,
            'points': question.points,
            'order': question.order,
            'explanation': question.explanation or '',
            'choices': [
                {
                    'id': choice.id,
                    'text': choice.text,
                    'is_correct': choice.is_correct,
                }
                for choice in question.choices.all().order_by('id')
            ]
        })
    return questions_payload


def _clean_choice_entries(question_type, payload):
    if question_type not in ('multiple_choice', 'true_false'):
        return [], None

    try:
        entries = json.loads(payload or '[]')
    except json.JSONDecodeError:
        return None, "Choices data could not be parsed."

    cleaned = []
    for entry in entries:
        text = (entry.get('text') or '').strip()
        if not text:
            continue
        cleaned.append({
            'text': text,
            'is_correct': bool(entry.get('is_correct')),
        })

    if question_type == 'multiple_choice':
        if len(cleaned) < 2:
            return None, "Multiple choice questions require at least two options."
        if not any(choice['is_correct'] for choice in cleaned):
            return None, "Select at least one correct option."
        return cleaned, None

    # true/false
    if len(cleaned) < 2:
        return None, "True/False questions must include True and False options."

    truth_map = {'true': None, 'false': None}
    for choice in cleaned:
        key = choice['text'].lower()
        if key in truth_map:
            truth_map[key] = choice['is_correct']

    if truth_map['true'] is None or truth_map['false'] is None:
        return None, "Include both True and False choices."

    normalized = [
        {'text': 'True', 'is_correct': truth_map['true']},
        {'text': 'False', 'is_correct': truth_map['false']},
    ]
    return normalized, None


@login_required(login_url='login')
def admin_dashboard(request):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    context = _get_admin_base_context(request)
    latest_products = MinasaProduct.objects.order_by('-date_added')[:6]
    context.update({
        'total_users': User.objects.count(),
        'total_quizzes': Quiz.objects.count(),
        'total_videos': Video.objects.count(),
        'total_slideshows': Slideshow.objects.count(),
        'total_festival_events': Content.objects.count(),
        'total_activities': QuizAttempt.objects.count(),
        'total_minasa_products': MinasaProduct.objects.count(),
        'latest_products': latest_products,
    })
    return render(request, 'admin-dashboard.html', context)


@login_required(login_url='login')
def admin_accounts(request):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    if request.method == 'POST' and 'user_id' in request.POST:
        action = request.POST.get('action')
        target_id = request.POST.get('user_id')
        try:
            target_user = User.objects.get(pk=target_id)
        except User.DoesNotExist:
            messages.error(request, "Selected admin could not be found.")
        else:
            if not _user_is_admin(target_user):
                messages.error(request, "Selected user is not an admin account.")
            elif target_user == request.user:
                messages.error(request, "You cannot modify your own status.")
            elif target_user.is_superuser and not request.user.is_superuser:
                messages.error(request, "Only a superuser can modify another superuser.")
            else:
                if action == 'block':
                    target_user.is_active = False
                    target_user.save(update_fields=['is_active'])
                    messages.success(request, f"{target_user.username} has been blocked.")
                elif action == 'unblock':
                    target_user.is_active = True
                    target_user.save(update_fields=['is_active'])
                    messages.success(request, f"{target_user.username} has been unblocked.")
                else:
                    messages.error(request, "Unknown action requested.")
        return redirect('admin_accounts')

    context = _get_admin_base_context(request)
    admin_users = User.objects.filter(Q(is_staff=True) | Q(is_superuser=True)).order_by('-date_joined')

    context.update({
        'admin_users': admin_users,
    })
    return render(request, 'admin-accounts.html', context)


@login_required(login_url='login')
def user_management(request):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    if request.method == 'POST' and request.POST.get('user_id'):
        action = request.POST.get('action')
        target_id = request.POST.get('user_id')
        try:
            target_user = User.objects.get(pk=target_id)
        except User.DoesNotExist:
            messages.error(request, "Selected user could not be found.")
        else:
            if _user_is_admin(target_user):
                messages.error(request, "You cannot modify an admin account from this page.")
            else:
                if action == 'block':
                    if target_user.is_active:
                        target_user.is_active = False
                        target_user.save(update_fields=['is_active'])
                        messages.success(request, f"{target_user.username} has been blocked.")
                    else:
                        messages.info(request, f"{target_user.username} is already blocked.")
                elif action == 'unblock':
                    if not target_user.is_active:
                        target_user.is_active = True
                        target_user.save(update_fields=['is_active'])
                        messages.success(request, f"{target_user.username} has been unblocked.")
                    else:
                        messages.info(request, f"{target_user.username} is already active.")
                else:
                    messages.error(request, "Unknown action requested.")
        return redirect('user_management')

    search_query = request.GET.get('search', '').strip()
    regular_users = User.objects.filter(is_staff=False, is_superuser=False)

    if search_query:
        regular_users = regular_users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )

    regular_users = regular_users.annotate(
        quiz_score=Coalesce('userprofile__quiz_score', Value(0)),
        minigame_score=Coalesce('userprofile__minigame_score', Value(0)),
    ).order_by('-date_joined')

    context = _get_admin_base_context(request)
    context.update({
        'regular_users': regular_users,
        'search_query': search_query,
    })
    return render(request, 'user-management.html', context)


@login_required(login_url='login')
def admin_content_manager(request):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    open_content_modal = False
    open_quiz_modal = False
    open_video_modal = False
    open_question_modal = False

    content_modal_object_id = ''
    quiz_modal_object_id = ''
    video_modal_object_id = ''
    question_modal_quiz_id = ''
    question_modal_quiz_title = ''
    question_modal_question_id = ''
    question_modal_mode = 'create'
    question_modal_choices_payload = '[]'

    requested_question_modal_quiz = request.GET.get('open_questions_for', '').strip()

    content_form = ContentQuickAddForm()
    quiz_form = QuizCreationForm()
    video_form = VideoForm()
    question_form = QuestionQuickForm()

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'content_save':
            object_id = request.POST.get('object_id')
            instance = Content.objects.filter(pk=object_id).first() if object_id else None
            content_form = ContentQuickAddForm(request.POST, instance=instance)
            if content_form.is_valid():
                saved = content_form.save()
                verb = "updated" if instance else "created"
                messages.success(request, f'Content "{saved.title}" {verb}.')
                return redirect('admin_content_manager')
            open_content_modal = True
            content_modal_object_id = object_id or ''

        elif action == 'quiz_save':
            object_id = request.POST.get('object_id')
            instance = Quiz.objects.filter(pk=object_id).first() if object_id else None
            quiz_form = QuizCreationForm(request.POST, instance=instance)
            if quiz_form.is_valid():
                saved = quiz_form.save()
                verb = "updated" if instance else "created"
                messages.success(request, f'Quiz "{saved.title}" {verb}.')
                return redirect('admin_content_manager')
            open_quiz_modal = True
            quiz_modal_object_id = object_id or ''

        elif action == 'video_save':
            object_id = request.POST.get('object_id')
            instance = Video.objects.filter(pk=object_id).first() if object_id else None
            video_form = VideoForm(request.POST, request.FILES, instance=instance)
            if video_form.is_valid():
                saved = video_form.save()
                verb = "updated" if instance else "created"
                messages.success(request, f'Video "{saved.title}" {verb}.')
                return redirect('admin_content_manager')
            open_video_modal = True
            video_modal_object_id = object_id or ''

        elif action == 'question_save':
            quiz_id = request.POST.get('quiz_id')
            question_id = request.POST.get('question_id')
            question_modal_quiz_id = quiz_id or ''
            question_modal_question_id = question_id or ''
            question_modal_mode = 'edit' if question_id else 'create'
            question_modal_choices_payload = request.POST.get('choices_payload', '[]')

            quiz = Quiz.objects.filter(pk=quiz_id).prefetch_related('questions__choices').first()
            if not quiz:
                messages.error(request, "Quiz not found.")
            else:
                question_modal_quiz_title = quiz.title
                instance = quiz.questions.filter(pk=question_id).first() if question_id else None
                question_form = QuestionQuickForm(request.POST, instance=instance)
                if question_form.is_valid():
                    desired_order = question_form.cleaned_data.get('order')
                    if question_id:
                        if desired_order in (None, ''):
                            desired_order = instance.order if instance and instance.order else 1
                    else:
                        if not desired_order or desired_order <= 0:
                            next_order = quiz.questions.aggregate(max_order=Max('order'))['max_order'] or 0
                            desired_order = next_order + 1

                    choices_data, error = _clean_choice_entries(
                        question_form.cleaned_data['question_type'],
                        question_modal_choices_payload
                    )
                    if error:
                        question_form.add_error(None, error)
                    else:
                        question = question_form.save(commit=False)
                        question.order = desired_order
                        question.quiz = quiz
                        question.save()
                        if choices_data is not None:
                            question.choices.all().delete()
                            for choice in choices_data:
                                Choice.objects.create(
                                    question=question,
                                    text=choice['text'],
                                    is_correct=choice['is_correct']
                                )
                        messages.success(
                            request,
                            f'Question "{question.text[:50]}{"..." if len(question.text) > 50 else ""}" saved.'
                        )
                        return redirect(f"{reverse('admin_content_manager')}?open_questions_for={quiz.id}")
            open_question_modal = True

        elif action == 'question_delete':
            quiz_id = request.POST.get('quiz_id')
            question_id = request.POST.get('question_id')
            quiz = Quiz.objects.filter(pk=quiz_id).first()
            if not quiz:
                messages.error(request, "Quiz not found.")
            else:
                deleted = quiz.questions.filter(pk=question_id).delete()[0]
                if deleted:
                    messages.success(request, "Question deleted.")
                else:
                    messages.error(request, "Question could not be deleted.")
            return redirect(f"{reverse('admin_content_manager')}?open_questions_for={quiz_id}")

        elif action == 'content_delete':
            object_id = request.POST.get('object_id')
            content = Content.objects.filter(pk=object_id).first()
            if not content:
                messages.error(request, "Content entry not found.")
            else:
                title = content.title
                content.delete()
                messages.success(request, f'Content "{title}" deleted.')
            return redirect('admin_content_manager')

        elif action == 'quiz_delete':
            object_id = request.POST.get('object_id')
            quiz = Quiz.objects.filter(pk=object_id).first()
            if not quiz:
                messages.error(request, "Quiz not found.")
            else:
                title = quiz.title
                quiz.delete()
                messages.success(request, f'Quiz "{title}" deleted.')
            return redirect('admin_content_manager')

        elif action == 'video_delete':
            object_id = request.POST.get('object_id')
            video = Video.objects.filter(pk=object_id).first()
            if not video:
                messages.error(request, "Video not found.")
            else:
                title = video.title
                if video.video_file:
                    video.video_file.delete(save=False)
                if video.thumbnail:
                    video.thumbnail.delete(save=False)
                video.delete()
                messages.success(request, f'Video "{title}" deleted.')
            return redirect('admin_content_manager')

        elif action == 'slideshow_delete':
            object_id = request.POST.get('object_id')
            slideshow = Slideshow.objects.filter(pk=object_id).first()
            if not slideshow:
                messages.error(request, "Slideshow not found.")
            else:
                title = slideshow.title
                for slide in slideshow.slides.all():
                    if slide.image:
                        slide.image.delete(save=False)
                slideshow.delete()
                messages.success(request, f'Slideshow "{title}" deleted.')
            return redirect('admin_content_manager')

    if not open_question_modal and requested_question_modal_quiz:
        question_modal_quiz_id = requested_question_modal_quiz
        open_question_modal = True
        question_modal_mode = 'create'

    section_filter = request.GET.get('section', 'all').lower()
    allowed_sections = {'all', 'content', 'quiz', 'video', 'slideshow'}
    if section_filter not in allowed_sections:
        section_filter = 'all'

    search_query = request.GET.get('search', '').strip()

    content_qs = Content.objects.annotate(
        quiz_count=Count('quizzes', distinct=True)
    ).order_by('-date_created', '-id')
    quiz_qs = Quiz.objects.select_related('content').prefetch_related('questions__choices').annotate(
        question_count=Count('questions', distinct=True)
    ).order_by('-created_at', '-id')
    video_qs = Video.objects.order_by('-created_at', '-id')
    slideshow_qs = Slideshow.objects.annotate(
        slide_count=Count('slides', distinct=True)
    ).order_by('-created_at', '-id')

    if search_query:
        content_qs = content_qs.filter(
            Q(title__icontains=search_query) |
            Q(body__icontains=search_query)
        )
        quiz_qs = quiz_qs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
        video_qs = video_qs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tags__icontains=search_query) |
            Q(category__icontains=search_query)
        )
        slideshow_qs = slideshow_qs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query)
        )

    section_counts = {
        'content': content_qs.count(),
        'quiz': quiz_qs.count(),
        'video': video_qs.count(),
        'slideshow': slideshow_qs.count(),
    }
    section_counts_all = sum(section_counts.values())

    content_items = list(content_qs[:25])
    quiz_items = list(quiz_qs[:25])
    for quiz in quiz_items:
        quiz.modal_questions = json.dumps(
            _serialize_quiz_questions(quiz),
            cls=DjangoJSONEncoder
        )
    question_modal_questions_json = '[]'
    if question_modal_quiz_id:
        for quiz in quiz_items:
            if str(quiz.id) == str(question_modal_quiz_id):
                question_modal_questions_json = quiz.modal_questions
                if not question_modal_quiz_title:
                    question_modal_quiz_title = quiz.title
                break
    video_items = list(video_qs[:18])
    slideshow_items = list(slideshow_qs[:18])

    total_matches = section_counts_all if section_filter == 'all' else section_counts.get(section_filter, 0)
    is_filtered_view = bool(search_query) or section_filter != 'all'
    has_results = total_matches > 0

    show_content_section = section_filter in ('all', 'content')
    show_quiz_section = section_filter in ('all', 'quiz')
    show_video_section = section_filter in ('all', 'video')
    show_slideshow_section = section_filter in ('all', 'slideshow')

    context = _get_admin_base_context(request)
    context.update({
        'total_contents': Content.objects.count(),
        'total_quizzes': Quiz.objects.count(),
        'total_videos': Video.objects.count(),
        'total_slideshows': Slideshow.objects.count(),
        'total_gallery_images': Slide.objects.filter(image__isnull=False).count(),
        'content_items': content_items,
        'quiz_items': quiz_items,
        'video_items': video_items,
        'slideshow_items': slideshow_items,
        'section_filter': section_filter,
        'section_counts': section_counts,
        'section_counts_all': section_counts_all,
        'search_query': search_query,
        'is_filtered_view': is_filtered_view,
        'has_results': has_results,
        'total_matches': total_matches,
        'show_content_section': show_content_section,
        'show_quiz_section': show_quiz_section,
        'show_video_section': show_video_section,
        'show_slideshow_section': show_slideshow_section,
        'reset_filters_url': reverse('admin_content_manager'),
        'content_form': content_form,
        'quiz_form': quiz_form,
        'video_form': video_form,
        'open_content_modal': open_content_modal,
        'open_quiz_modal': open_quiz_modal,
        'open_video_modal': open_video_modal,
        'question_form': question_form,
        'open_question_modal': open_question_modal,
        'content_modal_object_id': content_modal_object_id,
        'quiz_modal_object_id': quiz_modal_object_id,
        'video_modal_object_id': video_modal_object_id,
        'question_modal_quiz_id': question_modal_quiz_id,
        'question_modal_quiz_title': question_modal_quiz_title,
        'question_modal_question_id': question_modal_question_id,
        'question_modal_mode': question_modal_mode,
        'question_modal_choices_payload': question_modal_choices_payload,
        'question_modal_questions_json': question_modal_questions_json,
    })
    return render(request, 'content-manager-admin.html', context)


@login_required(login_url='login')
def admin_slideshow_editor(request, slideshow_id=None):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    slideshow_instance = None
    if slideshow_id is not None:
        slideshow_instance = get_object_or_404(Slideshow, pk=slideshow_id)

    formset_instance = slideshow_instance if slideshow_instance else Slideshow()

    if request.method == 'POST':
        slideshow_form = SlideshowForm(request.POST, instance=slideshow_instance)
        slide_formset = SlideFormSet(
            request.POST,
            request.FILES,
            instance=formset_instance,
            prefix='slides'
        )

        if slideshow_form.is_valid() and slide_formset.is_valid():
            slideshow = slideshow_form.save()
            slide_formset.instance = slideshow
            slide_formset.save()
            verb = "updated" if slideshow_instance else "created"
            messages.success(request, f'Slideshow "{slideshow.title}" {verb} successfully.')

            save_action = request.POST.get('save_action', 'save')
            if save_action == 'continue':
                return redirect('admin_slideshow_edit', slideshow_id=slideshow.id)
            if save_action == 'add_another':
                return redirect('admin_slideshow_create')
            return redirect('admin_content_manager')
    else:
        slideshow_form = SlideshowForm(instance=slideshow_instance)
        slide_formset = SlideFormSet(
            instance=formset_instance,
            prefix='slides'
        )

    context = _get_admin_base_context(request)
    context.update({
        'slideshow_form': slideshow_form,
        'slide_formset': slide_formset,
        'slideshow_instance': slideshow_instance,
        'is_editing_slideshow': slideshow_instance is not None,
        'page_title': 'Edit Slideshow' if slideshow_instance else 'Create Slideshow',
        'breadcrumbs': [
            {'label': 'Content Manager', 'url': reverse('admin_content_manager')},
            {'label': 'Manage Slideshow', 'url': ''},
        ],
    })
    return render(request, 'admin-slideshow-editor.html', context)


@login_required(login_url='login')
def performance_analytics(request):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    quiz_attempts = QuizAttempt.objects.count()
    avg_score = QuizAttempt.objects.aggregate(avg=Avg('score'))['avg'] or 0

    user_scores = User.objects.annotate(
        quiz_score=Coalesce('userprofile__quiz_score', Value(0)),
        minigame_score=Coalesce('userprofile__minigame_score', Value(0)),
    )

    top_quiz_users = user_scores.order_by('-quiz_score', 'username')[:10]
    top_minigame_users = user_scores.order_by('-minigame_score', 'username')[:10]

    context = _get_admin_base_context(request)
    context.update({
        'quiz_attempt_count': quiz_attempts,
        'average_quiz_score': round(avg_score, 2) if avg_score else 0,
        'recent_attempts': QuizAttempt.objects.select_related('user', 'quiz').order_by('-completed_at')[:5],
        'video_count': Video.objects.count(),
        'slideshow_count': Slideshow.objects.count(),
        'recent_users': User.objects.order_by('-date_joined')[:5],
        'top_quiz_users': top_quiz_users,
        'top_minigame_users': top_minigame_users,
        'total_quiz_players': user_scores.filter(quiz_score__gt=0).count(),
        'total_minigame_players': user_scores.filter(minigame_score__gt=0).count(),
    })
    return render(request, 'performance-analytics.html', context)


@login_required(login_url='login')
def admin_settings(request):
    guard = _admin_access_guard(request)
    if guard:
        return guard

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        if 'current_password' in request.POST:
            current_password = request.POST.get('current_password', '')
            new_password = request.POST.get('new_password', '')
            confirm_password = request.POST.get('confirm_password', '')

            if not request.user.check_password(current_password):
                messages.error(request, "Current password is incorrect.")
            elif new_password != confirm_password:
                messages.error(request, "New password and confirmation do not match.")
            else:
                try:
                    validate_password(new_password, request.user)
                except ValidationError as exc:
                    for error in exc:
                        messages.error(request, error)
                else:
                    request.user.set_password(new_password)
                    request.user.save()
                    update_session_auth_hash(request, request.user)
                    messages.success(request, "Password updated successfully.")
            return redirect('admin_settings')

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        profile_picture = request.FILES.get('profile_picture')

        errors = False

        if not username:
            messages.error(request, "Username is required.")
            errors = True
        elif User.objects.filter(username=username).exclude(pk=request.user.pk).exists():
            messages.error(request, "That username is already taken.")
            errors = True
        else:
            request.user.username = username

        if not email:
            messages.error(request, "Email is required.")
            errors = True
        elif User.objects.filter(email=email).exclude(pk=request.user.pk).exists():
            messages.error(request, "That email is already in use.")
            errors = True
        else:
            request.user.email = email

        if profile_picture:
            profile.profile_picture = profile_picture

        if not errors:
            request.user.save()
            profile.save()
            messages.success(request, "Profile updated successfully.")

        return redirect('admin_settings')

    context = _get_admin_base_context(request)
    return render(request, 'admin-settings.html', context)



# Interactive Media Views

def quiz_list(request):
    """Display list of available quizzes"""
    quizzes = Quiz.objects.filter(is_active=True).order_by('-created_at')
    total_quizzes = quizzes.count()
    
    # Add user's best attempts to each quiz
    if request.user.is_authenticated:
        for quiz in quizzes:
            best_attempt = QuizAttempt.objects.filter(
                user=request.user,
                quiz=quiz
            ).order_by('-score', 'time_taken').first()
            quiz.user_best_attempt = best_attempt
    
    paginator = Paginator(quizzes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    total_pages = max(paginator.num_pages, 1)
    
    user_profile = None
    user_attempt_stats = None
    
    if request.user.is_authenticated:
        try:
            user_profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            user_profile = None
        
        percentage_expression = Case(
            When(
                max_score__gt=0,
                then=F('score') * 100.0 / F('max_score')
            ),
            default=Value(0),
            output_field=FloatField()
        )
        
        user_attempt_stats = QuizAttempt.objects.filter(user=request.user).aggregate(
            count=Count('id'),
            completed_quizzes=Count('quiz', distinct=True),
            avg_score=Coalesce(
                Avg('score'),
                Value(0.0, output_field=FloatField())
            ),
            avg_percentage=Coalesce(
                Avg(percentage_expression),
                Value(0.0, output_field=FloatField())
            ),
            best_score=Coalesce(Max('score'), Value(0)),
        )
    
    context = {
        'page_obj': page_obj,
        'quizzes': page_obj,
        'total_quizzes': total_quizzes,
        'current_page': page_obj.number,
        'total_pages': total_pages,
        'user_profile': user_profile,
        'user_attempt_stats': user_attempt_stats,
    }
    return render(request, 'quiz_list.html', context)


@login_required
def take_quiz(request, quiz_id):
    """Take a quiz"""
    quiz = get_object_or_404(Quiz, id=quiz_id, is_active=True)
    
    if request.method == 'POST':
        form = QuizForm(quiz, request.POST)
        start_time = timezone.datetime.fromisoformat(request.POST.get('start_time'))
        
        if form.is_valid():
            # Calculate score
            score = 0
            max_score = 0
            time_taken = timezone.now() - start_time
            
            # Create quiz attempt
            attempt = QuizAttempt.objects.create(
                user=request.user,
                quiz=quiz,
                score=0,  # Will update below
                max_score=quiz.get_max_score(),
                time_taken=time_taken
            )
            
            # Process answers
            for question in quiz.questions.all():
                field_name = f'question_{question.id}'
                user_answer = form.cleaned_data.get(field_name)
                max_score += question.points
                
                if question.question_type in ['multiple_choice', 'true_false']:
                    if question.question_type == 'multiple_choice':
                        selected_choice = get_object_or_404(Choice, id=user_answer)
                        is_correct = selected_choice.is_correct
                    else:  # true_false
                        correct_choice = question.choices.filter(is_correct=True).first()
                        is_correct = (user_answer == 'true' and correct_choice and correct_choice.text.lower() == 'true') or \
                                   (user_answer == 'false' and correct_choice and correct_choice.text.lower() == 'false')
                        selected_choice = question.choices.filter(text__icontains=user_answer).first()
                    
                    if is_correct:
                        score += question.points
                    
                    UserAnswer.objects.create(
                        attempt=attempt,
                        question=question,
                        selected_choice=selected_choice,
                        is_correct=is_correct
                    )
                
                elif question.question_type == 'text':
                    # Simple text matching (could be enhanced)
                    correct_choice = question.choices.filter(is_correct=True).first()
                    is_correct = False
                    if correct_choice:
                        is_correct = user_answer.lower().strip() == correct_choice.text.lower().strip()
                    
                    if is_correct:
                        score += question.points
                    
                    UserAnswer.objects.create(
                        attempt=attempt,
                        question=question,
                        text_answer=user_answer,
                        is_correct=is_correct
                    )
            
            # Update attempt score
            attempt.score = score
            attempt.save()
            
            # Update user's best quiz score
            if hasattr(request.user, 'userprofile'):
                if score > request.user.userprofile.quiz_score:
                    request.user.userprofile.quiz_score = score
                    request.user.userprofile.save()
            
            return redirect('quiz_result', attempt_id=attempt.id)
    
    else:
        form = QuizForm(quiz)
    
    context = {
        'quiz': quiz,
        'form': form,
        'start_time': timezone.now().isoformat(),
    }
    return render(request, 'take_quiz.html', context)


@login_required
def quiz_result(request, attempt_id):
    """Display quiz results"""
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, user=request.user)
    answers = attempt.answers.all().select_related('question')
    
    # Pre-calculate duration breakdown for template display
    total_seconds = int(attempt.time_taken.total_seconds()) if attempt.time_taken else 0
    time_taken_minutes = total_seconds // 60
    time_taken_seconds = total_seconds % 60
    
    context = {
        'attempt': attempt,
        'answers': answers,
        'percentage': attempt.percentage_score(),
        'time_taken_minutes': time_taken_minutes,
        'time_taken_seconds': time_taken_seconds,
    }
    return render(request, 'quiz_result.html', context)


def slideshow_list(request):
    """Display list of available slideshows"""
    slideshows = Slideshow.objects.filter(is_active=True).order_by('-created_at')
    
    paginator = Paginator(slideshows, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'slideshows': page_obj,
    }
    return render(request, 'slideshow_list.html', context)


def slideshow_view(request, slideshow_id):
    """View a slideshow"""
    slideshow = get_object_or_404(Slideshow, id=slideshow_id, is_active=True)
    slides = slideshow.slides.all()
    
    context = {
        'slideshow': slideshow,
        'slides': slides,
    }
    return render(request, 'slideshow_view.html', context)


def video_list(request):
    """Display list of available videos"""
    videos = Video.objects.filter(is_active=True).order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        videos = videos.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tags__icontains=search_query)
        )
    
    # Category filter
    category = request.GET.get('category', '')
    if category:
        videos = videos.filter(category__icontains=category)
    
    # Get all categories for filter dropdown
    categories = Video.objects.filter(is_active=True).values_list('category', flat=True).distinct()
    categories = [cat for cat in categories if cat]  # Remove empty categories
    
    paginator = Paginator(videos, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'videos': page_obj,
        'search_query': search_query,
        'categories': categories,
        'selected_category': category,
    }
    return render(request, 'video_list.html', context)


def video_watch(request, video_id):
    """Watch a video"""
    video = get_object_or_404(Video, id=video_id, is_active=True)
    
    # Increment view count
    video.increment_view_count()
    
    # Get user progress if logged in
    progress = None
    if request.user.is_authenticated:
        progress, created = VideoProgress.objects.get_or_create(
            user=request.user,
            video=video,
            defaults={'progress_seconds': 0, 'completed': False}
        )
    
    # Get related videos
    related_videos = Video.objects.filter(
        is_active=True,
        category=video.category
    ).exclude(id=video.id)[:6]
    
    context = {
        'video': video,
        'progress': progress,
        'related_videos': related_videos,
    }
    return render(request, 'video_watch.html', context)


@login_required
@require_POST
def update_video_progress(request):
    """Update user's video progress via AJAX"""
    data = json.loads(request.body)
    video_id = data.get('video_id')
    progress_seconds = data.get('progress_seconds', 0)
    completed = data.get('completed', False)
    
    try:
        video = Video.objects.get(id=video_id, is_active=True)
        progress, created = VideoProgress.objects.get_or_create(
            user=request.user,
            video=video,
            defaults={'progress_seconds': progress_seconds, 'completed': completed}
        )
        
        if not created:
            progress.progress_seconds = progress_seconds
            progress.completed = completed
            progress.save()
        
        return JsonResponse({'status': 'success'})
    
    except Video.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Video not found'})


def interactive_media_home(request):
    """Interactive media home page - quizzes only"""
    quizzes = Quiz.objects.filter(is_active=True).order_by('-created_at')
    total_quizzes = quizzes.count()
    
    # Add user's best attempts to each quiz
    if request.user.is_authenticated:
        for quiz in quizzes:
            best_attempt = QuizAttempt.objects.filter(
                user=request.user,
                quiz=quiz
            ).order_by('-score', 'time_taken').first()
            quiz.user_best_attempt = best_attempt
    
    paginator = Paginator(quizzes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    total_pages = max(paginator.num_pages, 1)
    
    context = {
        'page_obj': page_obj,
        'quizzes': page_obj,
        'total_quizzes': total_quizzes,
        'current_page': page_obj.number,
        'total_pages': total_pages,
    }
    
    # Add user stats if logged in
    if request.user.is_authenticated:
        quiz_attempts = QuizAttempt.objects.filter(user=request.user).count()
        avg_score = QuizAttempt.objects.filter(user=request.user).aggregate(Avg('score'))['score__avg']
        best_score = QuizAttempt.objects.filter(user=request.user).aggregate(Max('score'))['score__max']
        
        context.update({
            'user_quiz_attempts': quiz_attempts,
            'user_avg_score': round(avg_score, 1) if avg_score else 0,
            'user_best_score': best_score or 0,
        })
    
    return render(request, 'interactive_media_home.html', context)


@login_required(login_url='login')
def content_manager(request):
    """Content manager page with gallery of all media content"""
    # Get additional media types for the gallery
    slideshows = Slideshow.objects.filter(is_active=True).order_by('-created_at')
    videos = Video.objects.filter(is_active=True).order_by('-created_at')
    
    # Get all slides with images for gallery
    slides_with_images = Slide.objects.filter(image__isnull=False).select_related('slideshow').order_by('-slideshow__created_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    content_type = request.GET.get('type', 'all')
    valid_types = {'all', 'video', 'slideshow', 'image'}
    if content_type not in valid_types:
        content_type = 'all'
    
    if search_query:
        slideshows = slideshows.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
        videos = videos.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tags__icontains=search_query)
        )
        slides_with_images = slides_with_images.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(slideshow__title__icontains=search_query)
        )
    
    # Filter by type
    if content_type == 'slideshow':
        videos = Video.objects.none()
        slides_with_images = Slide.objects.none()
    elif content_type == 'video':
        slideshows = Slideshow.objects.none()
        slides_with_images = Slide.objects.none()
    elif content_type == 'image':
        slideshows = Slideshow.objects.none()
        videos = Video.objects.none()
    
    # Pagination for each content type
    slideshow_paginator = Paginator(slideshows, 12)
    video_paginator = Paginator(videos, 12)
    image_paginator = Paginator(slides_with_images, 12)
    
    page_number = request.GET.get('page', 1)
    
    show_videos = (
        content_type == 'video'
        or (content_type == 'all' and video_paginator.count > 0)
    )
    show_slideshows = (
        content_type == 'slideshow'
        or (content_type == 'all' and slideshow_paginator.count > 0)
    )
    show_images = (
        content_type == 'image'
        or (content_type == 'all' and image_paginator.count > 0)
    )

    context = {
        'slideshows': slideshow_paginator.get_page(page_number),
        'videos': video_paginator.get_page(page_number),
        'gallery_images': image_paginator.get_page(page_number),
        'search_query': search_query,
        'content_type': content_type,
        'show_videos': show_videos,
        'show_slideshows': show_slideshows,
        'show_images': show_images,
    }
    
    return render(request, 'content_manager.html', context)


def _calculate_minigame_points(level, time_seconds):
    word_count = level.words.count()
    difficulty_label = (level.difficulty or '').lower()

    if 'hard' in difficulty_label:
        multiplier = 3
    elif 'medium' in difficulty_label:
        multiplier = 2
    elif 'easy' in difficulty_label:
        multiplier = 1.5
    else:
        multiplier = 1.2

    base_points = level.grid_size * max(word_count, 1) * 5 * multiplier
    penalty = max(int(time_seconds), 0) // 2
    return max(10, int(base_points - penalty))


def crossword_view(request):
    """Render crossword mini-game levels and word lists."""
    levels = GameLevel.objects.all()

    level_data = []
    for level in levels:
        words_list = [word.word for word in level.words.all()]
        level_data.append({
            'difficulty': level.difficulty,
            'grid_size': level.grid_size,
            'words': words_list
        })

    return render(request, 'crossword.html', {
        'levels': level_data
    })


@login_required(login_url='login')
@require_POST
def record_minigame_score(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, AttributeError, UnicodeDecodeError):
        return JsonResponse({'success': False, 'error': 'Invalid payload.'}, status=400)

    difficulty = (payload.get('difficulty') or '').strip()
    time_seconds = payload.get('time_seconds')

    if not difficulty or time_seconds is None:
        return JsonResponse({'success': False, 'error': 'Missing data.'}, status=400)

    try:
        time_seconds = int(time_seconds)
    except (TypeError, ValueError):
        return JsonResponse({'success': False, 'error': 'Invalid time value.'}, status=400)

    level = GameLevel.objects.filter(difficulty__iexact=difficulty).first()
    if not level:
        return JsonResponse({'success': False, 'error': 'Level not found.'}, status=404)

    points = _calculate_minigame_points(level, time_seconds)

    GameAttempt.objects.create(
        user=request.user,
        level=level,
        time_taken=timedelta(seconds=max(time_seconds, 0)),
        points=points
    )

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    is_new_best = points > profile.minigame_score
    if is_new_best:
        profile.minigame_score = points
        profile.save(update_fields=['minigame_score'])

    return JsonResponse({
        'success': True,
        'points': points,
        'best_score': profile.minigame_score,
        'is_new_best': is_new_best,
    })