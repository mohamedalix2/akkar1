from django.contrib import admin

from .models import Agent, Property, PropertyImage, Inquiry


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'city', 'price', 'property_type', 'is_for_rent', 'is_published')
    list_filter = ('city', 'property_type', 'is_for_rent', 'is_published')
    search_fields = ('title', 'city', 'address')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [PropertyImageInline]


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'rating')
    search_fields = ('name', 'phone')


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ('property', 'name', 'email', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'property__title')

