from django.contrib import admin
from .models import UserProfile, Property, RentalApplication

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user','role','phone','created_at',)
    list_filter = ('role',)
    search_fields = ('user__username','phone',)

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title','owner','city','monthly_rent','property_type','is_available',)
    list_filter = ('property_type','city','is_available',)
    search_fields = ('title','city','address',)

@admin.register(RentalApplication)
class RentalApplicationAdmin(admin.ModelAdmin):
    list_display = ('property','tenant','status','applied_at',)
    list_filter = ('status',)
    search_fields = ('property__title','tenant__username',)