from django.shortcuts import render,redirect
from django.contrib.auth.forms import UserCreationForm,PasswordChangeForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django import forms
# Create your views here.
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)  # add email field

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
    
def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")   # directly return the redirect
    else:
        form = CustomUserCreationForm()

    return render(request, "registration/register.html", {"form": form})
    
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib.auth.models import User

def login_view(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['password']

        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                error = "Invalid password"
        except User.DoesNotExist:
            error = "User with this email does not exist"
        
        return render(request, "registration/login.html", {"error": error})
    
    return render(request, "registration/login.html")
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def setpassword_view(request):
    form = PasswordChangeForm(request.user, request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            return redirect('login')

    return render(request, "registration/passwordchange_temp.html", {'form': form})
