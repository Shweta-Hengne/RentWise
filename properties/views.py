from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.conf import settings
from django.core.mail import send_mail
from .models import UserProfile, Property, RentalApplication
from .forms import PropertyForm, RentalApplicationForm

# HOME PAGE
def home(request):
    if not request.user.is_authenticated:
        return redirect('register')
    properties = Property.objects.filter(is_available=True).order_by('-created_at')[:6]
    return render(request,'properties/home.html',{'properties': properties})


# USER REGISTRATION
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        role = request.POST.get('role', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not all([full_name, username, email, role, password, confirm_password]):
            messages.error(request, 'Please fill in all required fields.')

        elif role not in ['owner', 'tenant']:
            messages.error(request, 'Please select a valid account type.')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif len(password) < 8:
            messages.error(request, 'Password must contain at least 8 characters.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Please choose another.')

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email is already registered.')

        else:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=full_name
                )

                UserProfile.objects.create(
                    user=user,
                    role=role,
                    phone=phone
                )

            messages.success(request, 'Registration successful! Please log in.')
            return redirect('login')

    return render(request, 'registration/register.html')


# USER LOGIN
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request,'Please enter your username and password.')
        else:
            user = authenticate(request,username=username,password=password)
            if user is not None:
                login(request, user)

                messages.success(request,f'Welcome back, {user.first_name or user.username}!')
                return redirect('dashboard')

            messages.error(request,'Invalid username or password.')

    return render(request,'registration/login.html')

# USER LOGOUT
@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)

        messages.success(request,'You have logged out successfully.')

        return redirect('register')

    return redirect('dashboard')

# USER DASHBOARD
@login_required
def dashboard(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user,defaults={'role': 'tenant'})
    context = {'profile': profile,}

    if profile.role == 'owner':
        properties = Property.objects.filter(owner=request.user)
        applications = RentalApplication.objects.filter(property__owner=request.user)

        context.update({'total_properties': properties.count(),
                        'available_properties': properties.filter(is_available=True).count(),
                        'occupied_properties': properties.filter(is_available=False).count(),
                        'total_applications': applications.count(),
                        'pending_applications': applications.filter(status='pending').count(),
                        'recent_properties': properties.order_by('-created_at')[:5],
                        'recent_applications': applications.select_related('property','tenant').order_by('-applied_at')[:5],})

    else:
        context['my_applications'] = (RentalApplication.objects.filter(tenant=request.user).select_related('property').order_by('-applied_at'))
        context['available_properties'] = Property.objects.filter(is_available=True).order_by('-created_at')[:6]

    return render(request,'properties/dashboard.html',context)

# PROPERTY LIST
@login_required
def property_list(request):
    city = request.GET.get('city', '').strip()
    property_type = request.GET.get('type', '').strip()
    max_rent = request.GET.get('max_rent', '').strip()

    properties = Property.objects.filter(is_available=True)

    if city:
        properties = properties.filter(city__iexact=city)

    if property_type:
        properties = properties.filter(property_type__iexact=property_type)

    if max_rent:
        try:
            properties = properties.filter(monthly_rent__lte=max_rent)
        except ValueError:
            pass

    return render(request, 'properties/property_list.html', {'properties': properties,'city': city,'property_type': property_type,'max_rent': max_rent,})

# PROPERTY DETAILS
@login_required
def property_detail(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)

    return render(request,'properties/property_detail.html',{'property': property_obj})

#  ADD PROPERTY
@login_required
def add_property(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user,defaults={'role': 'tenant'})

    if profile.role != 'owner':
        messages.error(request,'Only property owners can add properties.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PropertyForm(request.POST,request.FILES)

        if form.is_valid():
            property_obj = form.save(commit=False)
            property_obj.owner = request.user
            property_obj.save()

            messages.success(request,'Property added successfully.')
            return redirect('property_list')

    else:
        form = PropertyForm()

    return render(request,'properties/property_form.html',{'form': form,'page_title': 'Add Property',})

#EDIT PROPERTY
@login_required
def edit_property(request, pk):
    property_obj = get_object_or_404(Property,pk=pk,owner=request.user)

    if request.method == 'POST':
        form = PropertyForm(request.POST,request.FILES,instance=property_obj)

        if form.is_valid():
            form.save()
            messages.success(request,'Property updated successfully.')

            return redirect('property_detail',pk=property_obj.pk)

    else:
        form = PropertyForm(instance=property_obj)

    return render(request,'properties/property_form.html',{'form': form,'page_title': 'Edit Property','property': property_obj, })

#  DELETE PROPERTY
@login_required
def delete_property(request, pk):
    property_obj = get_object_or_404(Property,pk=pk,owner=request.user)

    if request.method == 'POST':
        property_obj.delete()
        messages.success(request,'Property deleted successfully.')

        return redirect('property_list')

    return render(request,'properties/property_confirm_delete.html',{'property': property_obj})

#  APPLY FOR A PROPERTY
@login_required
def apply_for_property(request, pk):
    property_obj = get_object_or_404(Property,pk=pk,is_available=True)
    profile, created = UserProfile.objects.get_or_create(user=request.user,defaults={'role': 'tenant'})

    if profile.role != 'tenant':
        messages.error(request,'Only tenants can apply for properties.')
        return redirect('property_detail',pk=property_obj.pk)
    already_applied = RentalApplication.objects.filter(property=property_obj,tenant=request.user).exists()

    if already_applied:
        messages.info(request,'You have already applied for this property.')
        return redirect('property_detail',pk=property_obj.pk)

    if request.method == 'POST':
        form = RentalApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.property = property_obj
            application.tenant = request.user
            application.save()

            messages.success(request,'Rental application submitted successfully.')

            return redirect('dashboard')

    else:
        form = RentalApplicationForm()

    return render(request,'properties/apply_property.html',{'form': form,'property': property_obj,})

#  PROPERTY OWNER'S APPLICATION LIST
@login_required
def application_list(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user,defaults={'role': 'tenant'})

    if profile.role != 'owner':
        messages.error(request,'This page is available only to property owners.')

        return redirect('dashboard')

    applications = (RentalApplication.objects.filter(property__owner=request.user).select_related('property','tenant').order_by('-applied_at'))

    return render(request,'properties/application_list.html',{'applications': applications})



#  APPROVE OR REJECT RENTAL APPLICATION
@login_required
def update_application_status(request, pk):
    if request.method != 'POST':
        return redirect('application_list')

    profile, created = UserProfile.objects.get_or_create(user=request.user,defaults={'role': 'tenant'})
    if profile.role != 'owner':
        messages.error(request,'Only property owners can update applications.')
        return redirect('dashboard')
    status = request.POST.get('status', '')

    if status not in ['approved', 'rejected']:
        messages.error(request,'Invalid application status.')
        return redirect('application_list')

    with transaction.atomic():
        application = get_object_or_404(RentalApplication.objects.select_for_update(),pk=pk,property__owner=request.user)
        property_obj = get_object_or_404(Property.objects.select_for_update(),pk=application.property_id)

        if application.status != 'pending':
            messages.error(request,'This application has already been processed.')

        elif (status == 'approved'and not property_obj.is_available):
            messages.error(request,'This property is no longer available.')

        else:
            application.status = status
            application.save(update_fields=['status'])
            if status == 'approved':
                property_obj.is_available = False
                property_obj.save(update_fields=['is_available'])
                messages.success(request,f'Application {status} successfully.')
    tenant = application.tenant
    property_obj = application.property

    if tenant.email:
        status_text = application.get_status_display()
        email_message = (f"Hello {tenant.get_full_name() or tenant.username},\n\n"f"The owner has reviewed your rental application.\n\n"f"Property: {property_obj.title}\n"f"City: {property_obj.city}\n"f"Monthly Rent: Rs. {property_obj.monthly_rent}\n"f"Application Status: {status_text}\n\n""Please log in to RentWise to view your application.")
        send_mail(subject=f"RentWise: Application {status_text}",message=email_message,from_email=settings.DEFAULT_FROM_EMAIL,recipient_list=[tenant.email],fail_silently=False,)
    return redirect('application_list')
