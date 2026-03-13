from django.urls import path, re_path

from . import views

app_name = 'listings'

urlpatterns = [
    path('', views.landing_page, name='home'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('terms-and-conditions/', views.terms_and_conditions, name='terms_and_conditions'),
    path('property-owners/', views.property_owners, name='property_owners'),
    path('contract-request/', views.contract_request, name='contract_request'),
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('properties/', views.property_list, name='property_list'),
    re_path(r'^properties/(?P<slug>[-a-zA-Z0-9_\u0600-\u06FF]+)/$', views.property_detail, name='property_detail'),
    
    # Agent Auth
    path('agent/login/', views.agent_login, name='agent_login'),
    path('agent/signup/', views.agent_signup, name='agent_signup'),
    path('agent/logout/', views.agent_logout, name='agent_logout'),
    
    # Agent Dashboard
    path('agent/', views.agent_dashboard, name='agent_dashboard'),
    path('agent/properties/add/', views.property_create, name='property_create'),
    path('agent/properties/<int:pk>/edit/', views.property_update, name='property_update'),
    path('agent/properties/<int:pk>/delete/', views.property_delete, name='property_delete'),
    path('agent/images/<int:pk>/delete/', views.delete_property_image, name='delete_property_image'),
    
    # Admin Auth
    path('admin/login/', views.admin_login, name='admin_login'),
    
    # Admin Dashboard
    path('dashboard/', views.admin_overview, name='admin_overview'),
    path('dashboard/properties/', views.admin_properties, name='admin_properties'),
    path('dashboard/agents/', views.admin_agents, name='admin_agents'),
    path('dashboard/inquiries/', views.admin_inquiries, name='admin_inquiries'),
    path('dashboard/reports/', views.admin_reports, name='admin_reports'),
]
