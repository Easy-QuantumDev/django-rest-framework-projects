from django.db import models
from django.conf import settings

class Task(models.Model):
    STATUS_CHOICE = [
        ('pending', 'Pending'),
    ('in_progress', 'In Progress'),
    ('completed', 'Completed'),
    ]
    PRIORITY = [
        ('low','Low'),
        ('medium','Medium'),
        ('high','High'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(max_length=500,null=True,blank=True)
    status = models.CharField(max_length=20,default='pending',choices=STATUS_CHOICE)
    priority = models.CharField(max_length=10,choices=PRIORITY)
    deadline = models.DateField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)



# Create your models here.
