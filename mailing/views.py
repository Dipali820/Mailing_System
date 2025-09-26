from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail as django_send_mail,get_connection,EmailMessage
from django.conf import settings
from .models import Mail
from .forms import ComposeForm

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from email.mime.text import MIMEText
import base64


#OAuth..
from google_auth_oauthlib.flow import Flow
from .models import UserOAuthToken

# Replace with your real Client ID and Client Secret
CLIENT_ID = "614076275729-kggg4k4s7lbvor9fhippd5dun7gro6vv.apps.googleusercontent.com"
CLIENT_SECRET = "****LL7B"
REDIRECT_URI = "http://127.0.0.1:8000/mail/oauth2callback/"
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

@login_required
def gmail_login(request):
    """
    Redirects user to Google OAuth2 authorization page
    """
    flow = Flow.from_client_config(
        client_config={
            "web": {
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            }
        },
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    auth_url, _ = flow.authorization_url(
        access_type='offline',          # Request refresh token
        include_granted_scopes='true'   # Keep previously granted permissions
    )

    return redirect(auth_url)


@login_required
def oauth2callback(request):
    """
    Handles the OAuth2 callback and stores credentials
    """
    code = request.GET.get('code')
    if not code:
        return redirect('dashboard')  # or show error

    flow = Flow.from_client_config(
        client_config={
            "web": {
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            }
        },
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    # Exchange code for access/refresh token
    flow.fetch_token(code=code)
    creds = flow.credentials

    # Store credentials in the database
    UserOAuthToken.objects.update_or_create(
        user=request.user,
        defaults={
            'access_token': creds.token,
            'refresh_token': creds.refresh_token,
            'token_uri': creds.token_uri,
            'client_id': creds.client_id,
            'client_secret': creds.client_secret,
            'scopes': ",".join(creds.scopes)
        }
    )

    return redirect('dashboard')  # or your inbox page



# Dashboard
@login_required
def dashboard(request):
    return render(request, "dashboard.html")


# Inbox view
def inbox(request):
   
    emails = Mail.objects.filter(
        recipient_email=request.user.email,  
        folder='Inbox'                       
    ).order_by('-timestamp')                  # Latest mails first disel
    inbox_count = emails.filter(is_read=False).count()  # Count of unread mails
    context = {'emails': emails,'current_folder': 'Inbox','inbox_count': inbox_count}
    return render(request, 'mailing/inbox.html', context)


# Sent view
def sent(request):
    """
    Show all mails where the logged-in user is the sender and folder is 'Sent'.
    """
    emails = Mail.objects.filter(
        sender=request.user,   # Only mails sent by this user
        folder='Sent'
    ).order_by('-timestamp')   # Latest mails first

    context = { 'emails': emails, 'current_folder': 'Sent'}
    return render(request, 'mailing/sent.html', context)


# Compose view
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from .forms import ComposeForm
from .models import Mail
from django.contrib.auth.models import User

@login_required
def compose(request):
    """
    Handles sending mail via Gmail API using OAuth2:
    1) Sends a real email from the logged-in user's Gmail
    2) Creates a mail in sender's Sent folder
    3) Creates a mail in recipient's Inbox folder if recipient exists
    """
    if request.method == "POST":
        form = ComposeForm(request.POST)
        if form.is_valid():
            to_email = form.cleaned_data['recipient_email']
            subject = form.cleaned_data['subject']
            body = form.cleaned_data['body']

            # Get user's OAuth2 token
            try:
                token = request.user.useroauthtoken
            except UserOAuthToken.DoesNotExist:
                return redirect('gmail_login')  # redirect to connect Gmail if not connected

            # Build Gmail API credentials
            creds = Credentials(
                token=token.access_token,
                refresh_token=token.refresh_token,
                token_uri=token.token_uri,
                client_id=token.client_id,
                client_secret=token.client_secret,
                scopes=token.scopes.split(',')
            )

            # Create Gmail API service
            service = build('gmail', 'v1', credentials=creds)

            # Prepare email
            message = MIMEText(body)
            message['to'] = to_email
            message['from'] = request.user.email
            message['subject'] = subject
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            # Send email
            service.users().messages().send(userId='me', body={'raw': raw}).execute()

            # Mail for sender (Sent folder)
            Mail.objects.create(
                sender=request.user,
                recipient_email=to_email,
                subject=subject,
                body=body,
                folder="Sent"
            )

            # Mail for recipient (Inbox folder) if exists
            if User.objects.filter(email=to_email).exists():
                Mail.objects.create(
                    sender=request.user,
                    recipient_email=to_email,
                    subject=subject,
                    body=body,
                    folder="Inbox"
                )

            return redirect("sent")  # redirect to Sent folder
    else:
        form = ComposeForm()

    return render(request, "mailing/compose.html", {"form": form})

# Read single mail view
def read_email(request, pk):
    """
    Display a single mail in detail.
    Marks the mail as read if the logged-in user is the recipient.
    """
    mail = get_object_or_404(Mail, pk=pk)
    if mail.recipient_email == request.user.email:
        mail.is_read = True
        mail.save()

    context = {'mail': mail}
    return render(request, "mailing/mail_detail.html", context)

def mail_detail(request, pk):
    mail = get_object_or_404(Mail, pk=pk)
    return render(request, "mail/mail_detail.html", {"mail": mail})
