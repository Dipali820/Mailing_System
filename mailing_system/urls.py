from django.contrib import admin
from django.urls import path,include
from mailing.views import *
from accounts.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', login_view, name="login"),       # root URL shows login
    path('dashboard/', dashboard, name='dashboard'),  # after login, redirect here
    path('mail/', include('mailing.urls')),   # /mail/ inbox, sent, etc
    path('register/', register, name="register"),
    path('logout/', logout_view, name="logout"),
    path('setpassword/', setpassword_view),
    
    #OAuth
    path('gmail-login/', gmail_login, name='gmail_login'),
    path('oauth2callback/', oauth2callback, name='oauth2callback'),
]

