# Create your views here.
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from django.shortcuts import render, redirect

from .models import Master


# Auth views
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            master = Master.objects.get(username=username)
            if check_password(password, master.password):
                request.session['master_id'] = master.id
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials')
        except Master.DoesNotExist:
            messages.error(request, 'Invalid credentials')

    return render(request, 'auth/login.html')


def logout_view(request):
    request.session.flush()

    return redirect('login')


def dashboard(request):
    if 'master_id' not in request.session:
        return redirect('login')

    liberty_quotes = [
        "Liberty, when it begins to take root, is a plant of rapid growth.",
        "The tree of liberty must be refreshed from time to time with the blood of patriots and tyrants.",
        "Where liberty dwells, there is my country.",
        "Liberty means responsibility. That is why most men dread it.",
        "The cause of freedom is the cause of God."
    ]

    return render(request, 'dashboard.html', {'quotes': liberty_quotes})
