
# admin.py
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from .models import Trainer, WorkoutPlan, Exercise

@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    list_display = ('name', 'experience', 'rating', 'medals', 'photo')
    search_fields = ('name', 'description', 'medals')
    list_filter = ('rating',)

class ExerciseInline(admin.StackedInline):
    model = Exercise
    extra = 3
    min_num = 1
    max_num = 10
    fields = ('name', 'sets', 'reps', 'description')

@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'view_link')
    inlines = [ExerciseInline]

    def view_link(self, obj):
        url = reverse('admin:main_workoutplan_change', args=[obj.id])
        return format_html('<a href="{}" target="_blank">Open</a>', url)
    view_link.short_description = 'Open Plan'
