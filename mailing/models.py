from django.db import models
from django.contrib.auth.models import User


class Mail(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_mails')
    recipient_email = models.EmailField(null=True)       # free email input
    subject = models.CharField(max_length=255)
    body = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    folder = models.CharField(max_length=50, default='Sent')
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.subject} - {self.sender.username}"
    
    
# this is  for store OAuth2 for each user
class UserOAuthToken(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    access_token = models.TextField()
    refresh_token = models.TextField()
    token_uri = models.TextField()
    client_id = models.TextField()
    client_secret = models.TextField()
    scopes = models.TextField()

    def __str__(self):
        return f"{self.user.username} OAuth2 Token"
