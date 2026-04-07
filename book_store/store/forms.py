from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Book, UsedBook, Category


# ─── REGISTER ─────────────────────────────────────────────────
class RegisterForm(UserCreationForm):
    email   = forms.EmailField(required=True)
    phone   = forms.CharField(max_length=15, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)

    class Meta:
        model  = User
        fields = ['username', 'email', 'phone', 'address', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── LOGIN ────────────────────────────────────────────────────
class LoginForm(forms.Form):
    username = forms.CharField(max_length=50)
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── BOOK FORM (admin) ────────────────────────────────────────
class BookForm(forms.ModelForm):
    class Meta:
        model  = Book
        fields = ['title', 'author', 'publisher', 'category',
                  'price', 'stock', 'description', 'cover_image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── CATEGORY FORM (admin) ────────────────────────────────────
class CategoryForm(forms.ModelForm):
    class Meta:
        model  = Category
        fields = ['category_name', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── USED BOOK FORM (customer) ────────────────────────────────
class UsedBookForm(forms.ModelForm):
    class Meta:
        model  = UsedBook
        fields = ['title', 'author', 'price', 'condition', 'description', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'