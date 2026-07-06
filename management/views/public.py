from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from ..models import ContactMessage, Feedback
from ..utils import log_action

def home(request):
    return render(request, 'public/home.html')

def about(request):
    return render(request, 'public/about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if name and email and subject and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contact')
        else:
            messages.error(request, "Please fill in all fields.")
            
    return render(request, 'public/contact.html')

def help_center(request):
    return render(request, 'public/help.html')

@login_required
def feedback(request):
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comments = request.POST.get('comments')
        
        if rating and comments:
            try:
                rating_val = int(rating)
                if 1 <= rating_val <= 5:
                    Feedback.objects.create(
                        user=request.user,
                        rating=rating_val,
                        comments=comments
                    )
                    log_action(request.user, f"Submitted feedback: {rating_val} stars", request)
                    messages.success(request, "Thank you for your feedback!")
                    return redirect('dashboard')
                else:
                    messages.error(request, "Rating must be between 1 and 5.")
            except ValueError:
                messages.error(request, "Invalid rating value.")
        else:
            messages.error(request, "Please complete all fields.")
            
    return render(request, 'public/feedback.html')
