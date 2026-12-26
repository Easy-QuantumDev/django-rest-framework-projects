from rest_framework.serializers import ModelSerializer
from rest_framework import serializers 
from .models import Task
from datetime import date
class TaskSerializer(ModelSerializer):

    class  Meta:
        model = Task
        fields = ['id','title','description','status','priority','deadline','created_at']

    def validate(self, attrs):
        attr= super().validate(attrs)
        
        errors = {}

        title = attrs.get('title', getattr(self.instance, 'title', None))
        
        description = attrs.get('description', getattr(self.instance, 'description', None))
        
        deadline = attrs.get('deadline', getattr(self.instance, 'deadline', None))
        
                
        if title is not None and  len(title) < 3 :
            errors['title'] = 'title is too short'


        if description is not None and  len(description) > 500 :
            errors['description'] = 'description is too long '


        if deadline is not None and  deadline < date.today():
            errors['deadline'] = 'deadline must be new or later'


        if errors:
            raise serializers.ValidationError(errors)    
        
        return attr
        
        
        
