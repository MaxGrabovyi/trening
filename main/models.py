from django.db import models
from django.contrib.auth.models import User

class Trainer(models.Model):
    name = models.CharField(max_length=100)
    users = models.ManyToManyField(User, related_name="trainers_collab")    
    description = models.TextField()
    experience = models.IntegerField()
    medals = models.CharField(max_length=255, blank=True)
    rating = models.FloatField(default=0)
    photo = models.ImageField(upload_to="trainers/", blank=True, null=True)
    photo_url = models.URLField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.photo_url and not self.photo:
            try:
                img_temp = NamedTemporaryFile(delete=True)
                response = requests.get(self.photo_url)
                img_temp.write(response.content)
                img_temp.flush()
                self.photo.save(f"{self.name}.jpg", File(img_temp), save=False)
            except Exception as e:
                print(f"Error downloading image: {e}")
        super().save(*args, **kwargs)

    def get_photo(self):
        return self.photo.url if self.photo else self.photo_url

    def __str__(self):
        return self.name
class WorkoutPlan(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

class Exercise(models.Model):
    workout_plan = models.ForeignKey('WorkoutPlan', on_delete=models.CASCADE, related_name='exercises')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    reps = models.IntegerField(default=0)   # <- дефолт 0
    sets = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.name} ({self.sets}x{self.reps})"
       


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name="messages")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} → {self.trainer.name}"
    

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name='bookings')
    date = models.DateField()
    time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled')
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"{self.user.username} → {self.trainer.name} on {self.date} at {self.time}"
