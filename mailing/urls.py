from django.urls import path
from mailing.views import*

urlpatterns = [
    # Redirects to inbox
    path('inbox/', inbox, name='inbox'),
    path('sent/', sent, name="sent"),
    #path('drafts/', drafts, name='drafts'),
    #path('trash/', trash, name='trash'),
    path('compose/', compose, name='compose'),
    path('read/<int:pk>/', read_email, name='read_email'),
    path("sent/<int:pk>/",mail_detail, name="mail_detail"),
]
