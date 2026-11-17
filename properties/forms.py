from django import forms
from .models import Property, RentalApplication, UserProfile

class RegistrationProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['role', 'phone']
        widgets = {
                'role': forms.Select(attrs={'class': 'form-select' }),
                'phone': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter phone number'}),
                }

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = ['title','description','property_type','address','city','monthly_rent','bedrooms','bathrooms','area_sqft','image','is_available',]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter property title'}),
            'description': forms.Textarea(attrs={'class': 'form-control','rows': 4}),
            'property_type': forms.Select(attrs={'class': 'form-select'}),
            'address': forms.TextInput(attrs={'class': 'form-control' }),
            'city': forms.TextInput(attrs={'class': 'form-control' }),
            'monthly_rent': forms.NumberInput(attrs={'class': 'form-control','min': '0.01','step': '0.01'}),
            'bedrooms': forms.NumberInput(attrs={'class': 'form-control','min': '1' }),
            'bathrooms': forms.NumberInput(attrs={'class': 'form-control','min': '1'}),
            'area_sqft': forms.NumberInput(attrs={'class': 'form-control', 'min': '0' }),
            }

    def clean_monthly_rent(self):
        rent = self.cleaned_data['monthly_rent']
        if rent <= 0:
            raise forms.ValidationError('Monthly rent must be greater than zero.')
        return rent

class RentalApplicationForm(forms.ModelForm):
    class Meta:
        model = RentalApplication
        fields = ['message']
        widgets = {'message': forms.Textarea(attrs={'class': 'form-control','rows': 4, 'placeholder': 'Introduce yourself to the property owner'})}