from django.db import models
from django.contrib.auth.models import AbstractUser,BaseUserManager

"""
UserManger is how to create a user baseOptions
"""
class UserManager(BaseUserManager):
    def create_user(self,email,password=None,**extra_fields):
        if not email:
            raise ValueError("email is required")
        
        email = self.normalize_email(email).strip()
        
        user = self.model(email=email,**extra_fields)
        
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    
    
    def create_superuser(self,email,password,**extra_fields):
        
        extra_fields.setdefault('is_staff',True)
        extra_fields.setdefault('is_superuser',True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError("Superuser must have is_staff=True")
        
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email,password,**extra_fields)



"""
this is the custom user model 
"""

class User(AbstractUser):
    
    email = models.EmailField(unique=True,null=False,blank=False)
    username = None
    
    objects = UserManager()
    
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []    




        

