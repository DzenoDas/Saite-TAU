"""
Definition of forms.
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import Comment
from .models import Blog

class BootstrapAuthenticationForm(AuthenticationForm):
    """Authentication form which uses boostrap CSS."""
    username = forms.CharField(max_length=254,
                               widget=forms.TextInput({
                                   'class': 'form-control',
                                   'placeholder': 'User name'}))
    password = forms.CharField(label=_("Password"),
                               widget=forms.PasswordInput({
                                   'class': 'form-control',
                                   'placeholder':'Password'}))

from django import forms

class FeedbackForm(forms.Form):
    name = forms.CharField(label='Имя', min_length=2, max_length=100)
    email = forms.EmailField(label='Email', required=False)
    rating = forms.IntegerField(label='Оценка (1-5)', min_value=1, max_value=5)
    product = forms.ChoiceField(label='Продукт', choices=[('soap1', 'Мыло 1'), ('soap2', 'Мыло 2')])  # Адаптируйте под продукты
    feedback = forms.CharField(label='Отзыв', widget=forms.Textarea, min_length=10)
    agree = forms.BooleanField(label='Согласие на обработку данных', required=True)

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        labels = {'text': "Комментарий"}


class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ('title', 'description', 'content', 'image',)
        labels = {'title': "Заголовок", 'description': "Краткое содержание", 'content': "Полное содержание", 'image': "Картинка"}