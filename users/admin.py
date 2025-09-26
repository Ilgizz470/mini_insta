from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Profile

# Регистрируем кастомного пользователя
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    pass

# Регистрируем профиль
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    pass
