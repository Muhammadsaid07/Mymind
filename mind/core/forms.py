from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, Post, Tag, Category

# ------------------------------
# Signup form
# ------------------------------
class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class':'form-control'}))
    last_name = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class':'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-control'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}))

    class Meta:
        model = User
        fields = ('username','first_name','last_name','email','password1','password2')
        widgets = {'username': forms.TextInput(attrs={'class':'form-control'})}

# ------------------------------
# User edit form
# ------------------------------
class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name','last_name','email')
        widgets = {
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
        }

# ------------------------------
# Profile edit form
# ------------------------------
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('bio','avatar')
        widgets = {'bio': forms.Textarea(attrs={'class':'form-control','rows':3})}

# ------------------------------
# Tag form
# ------------------------------
class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name']

    def clean_name(self):
        name = self.cleaned_data['name'][:15]  # truncate if too long
        return name

# ------------------------------
# Post form
# ------------------------------
class PostForm(forms.ModelForm):
    tags = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class':'form-control','placeholder':'Comma-separated tags, max 15 chars each'
    }))

    class Meta:
        model = Post
        fields = ['title','content','category','tags']
        widgets = {
            'title': forms.TextInput(attrs={'class':'form-control','maxlength':100}),
            'content': forms.Textarea(attrs={'class':'form-control','rows':5}),
            'category': forms.Select(attrs={'class':'form-control'}),
        }

    def clean_title(self):
        return self.cleaned_data['title'][:100]

    def clean_content(self):
        return self.cleaned_data['content'][:5000]

    def clean_tags(self):
        tags_input = self.cleaned_data.get('tags','')
        tags_list = [t.strip()[:15] for t in tags_input.split(',') if t.strip()]
        return ','.join(tags_list)
