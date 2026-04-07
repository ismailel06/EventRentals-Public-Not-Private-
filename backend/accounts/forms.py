from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(choices=[('USER', 'User/Renter'), ('OWNER', 'Owner')], required=True)
    id_card = forms.ImageField(required=True, help_text='Please upload a valid ID card for verification.')

    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'id_card', 'phone_number')

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'id_card', 'phone_number')

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'phone_number', 'id_card')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. john_doe',
                'autocomplete': 'username',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'you@example.com',
                'autocomplete': 'email',
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1 (555) 000-0000',
                'autocomplete': 'tel',
            }),
            'id_card': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,.pdf',
            }),
        }

