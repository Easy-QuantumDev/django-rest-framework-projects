from django.contrib import admin
from .models import Task

class AdminView(admin.ModelAdmin):
    list_display = ['user','title','status','priority','deadline','created_at']
    search_fields = ['title']
    list_filter = ['status', 'priority']    

admin.site.register(Task,AdminView)

# Register your models here.
