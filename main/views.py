from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Trainer, Message, WorkoutPlan
from .forms import ProfileForm
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.forms import UserCreationForm
from .forms import ProfileForm, CustomUserCreationForm
from django.db.models import Q
from django.db.models.query import QuerySet


def filter_by_name(request, queryset):
    query = request.GET.get('q')
    rating = request.GET.get('rating')
    order = request.GET.get('order')
    order_rating = request.GET.get('order_rating')

    if queryset.model.__name__ == 'Trainer':
        if query:
            if query.isdigit():
                queryset = queryset.filter(experience__gte=int(query))
            else:
                queryset = queryset.filter(name__icontains=query)

        if rating:
            try:
                rating_value = int(rating)
                queryset = queryset.filter(rating__gte=rating_value)
            except ValueError:
                pass

        if order == 'asc':
            queryset = queryset.order_by('name')
        elif order == 'desc':
            queryset = queryset.order_by('-name')

        if order_rating == 'high':
            queryset = queryset.order_by('-rating')  # від найвищого до найнижчого
        elif order_rating == 'low':
            queryset = queryset.order_by('rating')   # від найнижчого до найвищого

        return queryset

    if queryset.model.__name__ == 'WorkoutPlan':
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query)
            )
        return queryset

    return queryset

def index(request):
    filter_type = request.GET.get('filter', 'all')

    workoutplans = WorkoutPlan.objects.all() if filter_type in ['all', 'plans'] else WorkoutPlan.objects.none()
    trainers = Trainer.objects.all() if filter_type in ['all', 'trainers'] else Trainer.objects.none()

    if filter_type in ['all', 'trainers']:
        trainers = filter_by_name(request, trainers)

    if filter_type in ['all', 'plans']:
        workoutplans = filter_by_name(request, workoutplans)

    return render(request, 'main/index.html', {
        'workoutplans': workoutplans,
        'trainers': trainers,
        'filter_type': filter_type
    })



def view_workoutplan(request, pk):
    plan = get_object_or_404(WorkoutPlan, pk=pk)
    return render(request, 'main/view_workoutplan.html', {'plan': plan})


@login_required(login_url='login')
def trainer_detail(request, trainer_id):
    trainer = get_object_or_404(Trainer, id=trainer_id)
    messages_list = trainer.messages.all().order_by('-created_at')

    if request.method == "POST":
        content = request.POST.get("content")
        if content:
            Message.objects.create(sender=request.user, trainer=trainer, content=content)
            messages.success(request, "Повідомлення відправлено!")
            return redirect('trainer_detail', trainer_id=trainer.id)

    return render(request, "main/trainer_detail.html", {
    "trainer": trainer,
    "messages": messages_list
    })



def login_page(request):
    next_url = request.GET.get('next') or request.POST.get('next')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            if next_url:
                return redirect(next_url)

            return redirect('index')

        messages.error(request, "Невірний логін або пароль")

    return render(request, 'main/login.html', {'next': next_url})
# Логаут
def logout_page(request):
    logout(request)
    messages.info(request, "Ви вийшли з акаунту")
    return redirect('index')


def register_page(request):
    next_url = request.GET.get('next', '/')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            redirect_to = request.POST.get('next', '/')

            if url_has_allowed_host_and_scheme(
                redirect_to,
                allowed_hosts={request.get_host()}
            ):
                return redirect(redirect_to)

            return redirect('/')
    else:
        form = CustomUserCreationForm()

    return render(request, 'main/register.html', {'form': form, 'next': next_url})

@login_required(login_url='login')
def profile(request):
    user_messages = Message.objects.filter(sender=request.user).order_by('-created_at')
    trainers_collab = Trainer.objects.filter(messages__sender=request.user).distinct()
    
    return render(request, 'main/profile.html', {
    "user": request.user,
    "messages": user_messages,
    "trainers_collab": trainers_collab,
    })



@login_required(login_url='login')
def edit_profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile!")
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    
    return render(request, "main/edit_profile.html", {"form": form})



def login_page(request):
    next_url = request.GET.get('next') or request.POST.get('next')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            if next_url:
                return redirect(next_url)
            return redirect('index')

        messages.error(request, "wrong password")

    return render(request, 'main/login.html', {'next': next_url})
