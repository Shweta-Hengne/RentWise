from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    ROLE_CHOICES = [('owner', 'Owner'),('tenant', 'Tenant'),]
    user = models.OneToOneField(User,on_delete=models.CASCADE)
    role = models.CharField(max_length=10,choices=ROLE_CHOICES,default='tenant')
    phone = models.CharField(max_length=15,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Property(models.Model):
    PROPERTY_TYPES = [('apartment', 'Apartment'),('house', 'House'),('villa', 'Villa'),('room', 'Room'), ('commercial', 'Commercial'),]
    owner = models.ForeignKey(User,on_delete=models.CASCADE,related_name='properties')
    title = models.CharField(max_length=200)
    description = models.TextField()
    property_type = models.CharField(max_length=20,choices=PROPERTY_TYPES)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    monthly_rent = models.DecimalField(max_digits=10,decimal_places=2)
    bedrooms = models.PositiveIntegerField(default=1)
    bathrooms = models.PositiveIntegerField(default=1)
    area_sqft = models.PositiveIntegerField(default=0)
    image = models.URLField(max_length=1000,blank=True,null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class RentalApplication(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'),('approved', 'Approved'),('rejected', 'Rejected'),]
    property = models.ForeignKey(Property,on_delete=models.CASCADE,related_name='applications')
    tenant = models.ForeignKey(User,on_delete=models.CASCADE,related_name='rental_applications')
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10,choices=STATUS_CHOICES,default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['property', 'tenant'],name='unique_tenant_property_application')]

    def __str__(self):
        return (f"{self.tenant.username} - "f"{self.property.title}")

    class Notification(models.Model):
        user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='rentwise_notifications')
        message = models.CharField(max_length=500)
        is_read = models.BooleanField(default=False)
        created_at = models.DateTimeField(auto_now_add=True)

        class Meta:
            ordering = ['-created_at']

        def __str__(self):
            return f'{self.user.username}: {self.message[:50]}'