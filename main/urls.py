from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='index'),  # головна
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('logout/', views.logout_page, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('trainer/<int:trainer_id>/', views.trainer_detail, name='trainer_detail'),
    path('workoutplan/<int:pk>/', views.view_workoutplan, name='view_workoutplan'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
