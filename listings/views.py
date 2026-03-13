from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from django.contrib import messages
import json

from .forms import InquiryForm, PropertyForm, SearchForm
from .models import Agent, Inquiry, Property, PropertyImage
from .permissions import (
    is_admin, is_agent, is_admin_or_agent,
    admin_required, agent_required, admin_or_agent_required,
    guest_required, can_edit_property, can_delete_property
)


@guest_required
def agent_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            return render(request, 'listings/agent_login.html', {'error': 'الرجاء إدخال اسم المستخدم وكلمة المرور'})
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Check if user is admin - redirect to admin
            if user.is_staff:
                login(request, user)
                messages.success(request, 'مرحباً بك يا مدير')
                return redirect('listings:admin_overview')
            # Check if user has agent profile
            elif hasattr(user, 'agent_profile') and user.agent_profile is not None:
                login(request, user)
                messages.success(request, f'مرحباً بك {user.agent_profile.name}')
                return redirect('listings:agent_dashboard')
            else:
                return render(request, 'listings/agent_login.html', {'error': 'ليس لديك صلاحية الوصول للوحة الوكيل'})
        else:
            return render(request, 'listings/agent_login.html', {'error': 'اسم المستخدم أو كلمة المرور غير صحيحة'})
    
    return render(request, 'listings/agent_login.html')


def agent_logout(request):
    logout(request)
    return redirect('listings:home')


@guest_required
def admin_login(request):
    if request.GET.get('logout') == '1':
        logout(request)
        messages.success(request, 'تم تسجيل الخروج بنجاح')
        return redirect('listings:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            return render(request, 'listings/admin_login.html', {'error': 'الرجاء إدخال اسم المستخدم وكلمة المرور'})
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and (user.is_staff or user.is_superuser):
            login(request, user)
            messages.success(request, f'مرحباً بك يا {user.get_full_name() or user.username}')
            return redirect('listings:admin_overview')
        else:
            return render(request, 'listings/admin_login.html', {'error': 'اسم المستخدم أو كلمة المرور غير صحيحة'})
    
    return render(request, 'listings/admin_login.html')


def agent_signup(request):
    if request.user.is_authenticated:
        return redirect('listings:agent_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        
        if password1 != password2:
            return render(request, 'listings/agent_signup.html', {'error': 'كلمتا المرور غير متطابقتين'})
        
        if User.objects.filter(username=username).exists():
            return render(request, 'listings/agent_signup.html', {'error': 'اسم المستخدم مسجل بالفعل'})
        
        if User.objects.filter(email=email).exists():
            return render(request, 'listings/agent_signup.html', {'error': 'البريد الإلكتروني مسجل بالفعل'})
        
        user = User.objects.create_user(username=username, email=email, password=password1)
        Agent.objects.create(user=user, name=name, phone=phone)
        
        login(request, user)
        return redirect('listings:agent_dashboard')
    
    return render(request, 'listings/agent_signup.html')


def landing_page(request):
    properties = Property.objects.filter(is_published=True).order_by('-created_at')[:6]
    form = SearchForm(request.GET or None)
    context = {
        'properties': properties,
        'form': form,
    }
    return render(request, 'listings/home.html', context)


def property_list(request):
    qs = Property.objects.filter(is_published=True)
    form = SearchForm(request.GET or None)

    if form.is_valid():
        data = form.cleaned_data
        if data.get('q'):
            qs = qs.filter(title__icontains=data['q'])
        if data.get('city'):
            qs = qs.filter(city__icontains=data['city'])
        if data.get('min_price') is not None:
            qs = qs.filter(price__gte=data['min_price'])
        if data.get('max_price') is not None:
            qs = qs.filter(price__lte=data['max_price'])
        if data.get('bedrooms') is not None:
            qs = qs.filter(bedrooms__gte=data['bedrooms'])
        if data.get('property_type'):
            qs = qs.filter(property_type=data['property_type'])

    paginator = Paginator(qs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'form': form,
    }
    return render(request, 'listings/property_list.html', context)


def property_detail(request, slug):
    property_obj = get_object_or_404(Property, slug=slug, is_published=True)
    inquiry_form = InquiryForm(request.POST or None)

    if request.method == 'POST' and inquiry_form.is_valid():
        inquiry = inquiry_form.save(commit=False)
        inquiry.property = property_obj
        inquiry.save()
        return redirect('listings:property_detail', slug=slug)

    context = {
        'property': property_obj,
        'inquiry_form': inquiry_form,
    }
    return render(request, 'listings/property_detail.html', context)


@agent_required
def agent_dashboard(request):
    agent = request.user.agent_profile
    properties = Property.objects.filter(agent=agent)
    context = {
        'properties': properties,
        'agent': agent,
    }
    return render(request, 'listings/agent_dashboard.html', context)


@agent_required
def property_create(request):
    agent = request.user.agent_profile
    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES)
        if form.is_valid():
            prop = form.save(commit=False)
            prop.agent = agent
            prop.save()
            
            images = request.FILES.getlist('images')
            for img in images:
                PropertyImage.objects.create(property=prop, image=img)
            
            messages.success(request, 'تم إضافة العقار بنجاح')
            return redirect('listings:agent_dashboard')
    else:
        form = PropertyForm()
    return render(request, 'listings/property_form.html', {'form': form})


@agent_required
def property_update(request, pk):
    agent = request.user.agent_profile
    property_obj = get_object_or_404(Property, pk=pk, agent=agent)
    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES, instance=property_obj)
        if form.is_valid():
            form.save()
            
            images = request.FILES.getlist('images')
            for img in images:
                PropertyImage.objects.create(property=property_obj, image=img)
            
            messages.success(request, 'تم تحديث العقار بنجاح')
            return redirect('listings:agent_dashboard')
    else:
        form = PropertyForm(instance=property_obj)
    return render(request, 'listings/property_form.html', {'form': form, 'property': property_obj})


@agent_required
def property_delete(request, pk):
    agent = request.user.agent_profile
    property_obj = get_object_or_404(Property, pk=pk, agent=agent)
    if request.method == 'POST':
        property_obj.delete()
        messages.success(request, 'تم حذف العقار بنجاح')
        return redirect('listings:agent_dashboard')
    return render(request, 'listings/property_confirm_delete.html', {'property': property_obj})


@agent_required
def delete_property_image(request, pk):
    agent = request.user.agent_profile
    image = get_object_or_404(PropertyImage, pk=pk, property__agent=agent)
    property_pk = image.property.pk
    image.delete()
    messages.success(request, 'تم حذف الصورة بنجاح')
    return redirect('listings:property_update', pk=property_pk)


def privacy_policy(request):
    return render(request, 'listings/privacy_policy.html')


def terms_and_conditions(request):
    return render(request, 'listings/terms_and_conditions.html')


def property_owners(request):
    return render(request, 'listings/property_owners.html')


def contract_request(request):
    if request.method == 'POST':
        return render(request, 'listings/contract_request.html', {'success': True})
    return render(request, 'listings/contract_request.html')


def contact(request):
    if request.method == 'POST':
        return render(request, 'listings/contact.html', {'success': True})
    return render(request, 'listings/contact.html')


def about(request):
    return render(request, 'listings/about.html')


@admin_required
def admin_overview(request):
    total_properties = Property.objects.count()
    total_published = Property.objects.filter(is_published=True).count()
    total_for_rent = Property.objects.filter(is_for_rent=True).count()
    total_for_sale = Property.objects.filter(is_for_rent=False).count()

    total_agents = Agent.objects.count()
    total_inquiries = Inquiry.objects.count()

    recent_properties = Property.objects.select_related('agent')[:5]
    recent_inquiries = Inquiry.objects.select_related('property')[:5]

    by_city = (
        Property.objects.values('city')
        .annotate(total=Count('id'))
        .order_by('-total')[:7]
    )
    by_type = (
        Property.objects.values('property_type')
        .annotate(total=Count('id'))
        .order_by('-total')
    )

    context = {
        'total_properties': total_properties,
        'total_published': total_published,
        'total_for_rent': total_for_rent,
        'total_for_sale': total_for_sale,
        'total_agents': total_agents,
        'total_inquiries': total_inquiries,
        'recent_properties': recent_properties,
        'recent_inquiries': recent_inquiries,
        'by_city': json.dumps(list(by_city)),
        'by_type': json.dumps(list(by_type)),
        'unread_inquiries': 0,
    }
    return render(request, 'listings/admin_overview.html', context)


@user_passes_test(is_admin, login_url='listings:admin_login')
def admin_properties(request):
    properties = Property.objects.select_related('agent').order_by('-created_at')
    
    search = request.GET.get('q')
    if search:
        properties = properties.filter(title__icontains=search) | properties.filter(city__icontains=search)
    
    status = request.GET.get('status')
    if status == 'published':
        properties = properties.filter(is_published=True)
    elif status == 'draft':
        properties = properties.filter(is_published=False)
    
    paginator = Paginator(properties, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {'page_obj': page_obj, 'unread_inquiries': 0}
    return render(request, 'listings/admin_properties.html', context)


@user_passes_test(is_admin, login_url='listings:admin_login')
def admin_agents(request):
    agents = Agent.objects.prefetch_related('properties').order_by('-created_at')
    
    search = request.GET.get('q')
    if search:
        agents = agents.filter(name__icontains=search)
    
    paginator = Paginator(agents, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {'page_obj': page_obj, 'unread_inquiries': 0}
    return render(request, 'listings/admin_agents.html', context)


@user_passes_test(is_admin, login_url='listings:admin_login')
def admin_inquiries(request):
    inquiries = Inquiry.objects.select_related('property').order_by('-created_at')
    
    search = request.GET.get('q')
    if search:
        inquiries = inquiries.filter(name__icontains=search) | inquiries.filter(email__icontains=search)
    
    paginator = Paginator(inquiries, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {'page_obj': page_obj, 'unread_inquiries': 0}
    return render(request, 'listings/admin_inquiries.html', context)


@user_passes_test(is_admin, login_url='listings:admin_login')
def admin_reports(request):
    total_properties = Property.objects.count()
    total_published = Property.objects.filter(is_published=True).count()
    total_for_rent = Property.objects.filter(is_for_rent=True).count()
    total_for_sale = Property.objects.filter(is_for_rent=False).count()
    total_agents = Agent.objects.count()
    total_inquiries = Inquiry.objects.count()
    
    by_city = Property.objects.values('city').annotate(total=Count('id')).order_by('-total')
    by_type = Property.objects.values('property_type').annotate(total=Count('id')).order_by('-total')
    
    recent_properties = Property.objects.select_related('agent')[:20]
    recent_inquiries = Inquiry.objects.select_related('property')[:20]
    
    context = {
        'total_properties': total_properties,
        'total_published': total_published,
        'total_for_rent': total_for_rent,
        'total_for_sale': total_for_sale,
        'total_agents': total_agents,
        'total_inquiries': total_inquiries,
        'by_city': json.dumps(list(by_city)),
        'by_type': json.dumps(list(by_type)),
        'recent_properties': recent_properties,
        'recent_inquiries': recent_inquiries,
        'unread_inquiries': 0,
    }
    return render(request, 'listings/admin_reports.html', context)

