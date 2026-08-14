from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Order, CustomerProfile


class CheckoutForm(forms.Form):
    guest_name = forms.CharField(max_length=200, label='Họ và tên', widget=forms.TextInput(attrs={'class': 'form-control'}))
    guest_email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'form-control'}))
    guest_phone = forms.CharField(max_length=20, label='Số điện thoại', widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_address = forms.CharField(label='Địa chỉ giao hàng', widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))
    payment_method = forms.ChoiceField(
        label='Phương thức thanh toán',
        choices=Order.PAYMENT_CHOICES,
        widget=forms.RadioSelect,
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user and user.is_authenticated:
            profile = getattr(user, 'profile', None)
            self.fields['guest_name'].initial = user.get_full_name() or user.username
            self.fields['guest_email'].initial = user.email
            if profile:
                self.fields['guest_phone'].initial = profile.phone
                self.fields['shipping_address'].initial = profile.default_address


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            CustomerProfile.objects.create(user=user)
        return user
