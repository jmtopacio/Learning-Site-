from django import forms
from django.forms import inlineformset_factory
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import (
    ContactMessage, UserProfile, Quiz, Question, Choice, QuizAttempt,
    Slideshow, Slide, Video, Content
)

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'message': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Type your message here...'}),
        }

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

class ProfileUpdateForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False, widget=forms.FileInput(attrs={'accept': 'image/*'}))
    
    class Meta:
        model = UserProfile
        fields = ['bio', 'location', 'birth_date', 'phone_number', 'profile_picture', 'favorite_cookie', 'interests']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about yourself...'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country'}),
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'phone_number': forms.TextInput(attrs={'placeholder': '+1234567890'}),
            'favorite_cookie': forms.TextInput(attrs={'placeholder': 'What\'s your favorite cookie?'}),
            'interests': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us about your interests in sustainable living and traditional crafts'}),
        }

class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, help_text='Required.')
    last_name = forms.CharField(max_length=30, required=True, help_text='Required.')
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add CSS classes to form fields
        self.fields['username'].widget.attrs.update({'class': 'form-input'})
        self.fields['first_name'].widget.attrs.update({'class': 'form-input'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-input'})
        self.fields['email'].widget.attrs.update({'class': 'form-input'})
        self.fields['password1'].widget.attrs.update({'class': 'form-input password-input'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input password-input'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create UserProfile with default values
            UserProfile.objects.create(
                user=user,
                quiz_score=0,
                minigame_score=0
            )
        return user


# Interactive Media Forms

class QuizForm(forms.Form):
    """Dynamic form for taking quizzes"""
    
    def __init__(self, quiz, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.quiz = quiz
        
        for question in quiz.questions.all():
            field_name = f'question_{question.id}'
            
            if question.question_type == 'multiple_choice':
                choices = [(choice.id, choice.text) for choice in question.choices.all()]
                self.fields[field_name] = forms.ChoiceField(
                    label=question.text,
                    choices=choices,
                    widget=forms.RadioSelect(attrs={'class': 'quiz-choice'}),
                    required=True
                )
            elif question.question_type == 'true_false':
                self.fields[field_name] = forms.ChoiceField(
                    label=question.text,
                    choices=[('true', 'True'), ('false', 'False')],
                    widget=forms.RadioSelect(attrs={'class': 'quiz-choice'}),
                    required=True
                )
            elif question.question_type == 'text':
                self.fields[field_name] = forms.CharField(
                    label=question.text,
                    widget=forms.TextInput(attrs={
                        'class': 'form-input',
                        'placeholder': 'Enter your answer...'
                    }),
                    required=True
                )


class QuizCreationForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'description', 'content', 'difficulty_level', 'time_limit', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'Quiz Title'}),
            'description': forms.Textarea(attrs={'class': 'modal-input', 'rows': 3}),
            'content': forms.Select(attrs={'class': 'modal-input'}),
            'difficulty_level': forms.Select(attrs={'class': 'modal-input'}),
            'time_limit': forms.NumberInput(attrs={'class': 'modal-input', 'min': 1}),
            'is_active': forms.CheckboxInput(attrs={'class': 'modal-input'}),
        }


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['text', 'question_type', 'points', 'explanation', 'order']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'question_type': forms.Select(attrs={'class': 'form-select'}),
            'points': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'explanation': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'order': forms.NumberInput(attrs={'class': 'form-input', 'min': 0}),
        }


class ChoiceForm(forms.ModelForm):
    class Meta:
        model = Choice
        fields = ['text', 'is_correct']
        widgets = {
            'text': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Choice text'}),
            'is_correct': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }


class SlideshowForm(forms.ModelForm):
    class Meta:
        model = Slideshow
        fields = ['title', 'description', 'category', 'auto_advance', 'slide_duration', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'admin-input', 'placeholder': 'Slideshow Title'}),
            'description': forms.Textarea(attrs={'class': 'admin-input', 'rows': 3}),
            'category': forms.TextInput(attrs={'class': 'admin-input', 'placeholder': 'Category'}),
            'auto_advance': forms.CheckboxInput(attrs={'class': 'admin-input'}),
            'slide_duration': forms.NumberInput(attrs={'class': 'admin-input', 'min': 1}),
            'is_active': forms.CheckboxInput(attrs={'class': 'admin-input'}),
        }


SlideFormSet = inlineformset_factory(
    Slideshow,
    Slide,
    fields=['title', 'content', 'image', 'order', 'transition_effect'],
    extra=1,
    can_delete=True,
    widgets={
        'title': forms.TextInput(attrs={'class': 'admin-input', 'placeholder': 'Slide title'}),
        'content': forms.Textarea(attrs={'class': 'admin-input', 'rows': 2, 'placeholder': 'Narration or caption'}),
        'image': forms.ClearableFileInput(attrs={'class': 'admin-input'}),
        'order': forms.NumberInput(attrs={'class': 'admin-input', 'min': 0}),
        'transition_effect': forms.Select(attrs={'class': 'admin-input'}),
    }
)


class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'description', 'video_file', 'video_url', 'thumbnail', 'category', 'tags', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'Video Title'}),
            'description': forms.Textarea(attrs={'class': 'modal-input', 'rows': 4}),
            'video_file': forms.ClearableFileInput(attrs={'class': 'modal-input'}),
            'video_url': forms.URLInput(attrs={'class': 'modal-input', 'placeholder': 'https://...'}),
            'thumbnail': forms.ClearableFileInput(attrs={'class': 'modal-input'}),
            'category': forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'Category'}),
            'tags': forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'tag1, tag2, tag3'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'modal-input'}),
        }


class VideoProgressForm(forms.Form):
    """Form to update video progress"""
    progress_seconds = forms.IntegerField(min_value=0)
    completed = forms.BooleanField(required=False)


class QuestionQuickForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['text', 'question_type', 'points', 'order', 'explanation']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'modal-input', 'rows': 4, 'placeholder': 'Enter the question prompt'}),
            'question_type': forms.Select(attrs={'class': 'modal-input'}),
            'points': forms.NumberInput(attrs={'class': 'modal-input', 'min': 1}),
            'order': forms.NumberInput(attrs={'class': 'modal-input', 'min': 0}),
            'explanation': forms.Textarea(attrs={'class': 'modal-input', 'rows': 2, 'placeholder': 'Optional explanation shown after answering'}),
        }


class ContentQuickAddForm(forms.ModelForm):
    class Meta:
        model = Content
        fields = ['title', 'section', 'order', 'body']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'modal-input',
                'placeholder': 'Enter content title',
                'required': True,
            }),
            'section': forms.Select(attrs={
                'class': 'modal-input',
            }),
            'order': forms.NumberInput(attrs={
                'class': 'modal-input',
                'min': 0,
            }),
            'body': forms.Textarea(attrs={
                'class': 'modal-input',
                'rows': 6,
                'placeholder': 'Content body',
            }),
        }
