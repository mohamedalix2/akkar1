from django import forms

from .models import Inquiry, Property


class SearchForm(forms.Form):
    q = forms.CharField(
        label='كلمة البحث',
        required=False,
        widget=forms.TextInput(
            attrs={
                'class': 'w-full px-4 py-2 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'كلمة البحث',
            }
        ),
    )
    city = forms.CharField(
        label='المدينة',
        required=False,
        widget=forms.TextInput(
            attrs={
                'class': 'w-full px-4 py-2 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'المدينة',
            }
        ),
    )
    min_price = forms.IntegerField(
        label='أقل سعر',
        required=False,
        widget=forms.NumberInput(
            attrs={
                'class': 'w-full px-4 py-2 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'أقل سعر',
            }
        ),
    )
    max_price = forms.IntegerField(
        label='أعلى سعر',
        required=False,
        widget=forms.NumberInput(
            attrs={
                'class': 'w-full px-4 py-2 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'أعلى سعر',
            }
        ),
    )
    bedrooms = forms.IntegerField(
        label='عدد الغرف',
        required=False,
        widget=forms.NumberInput(
            attrs={
                'class': 'w-full px-4 py-2 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'عدد الغرف',
            }
        ),
    )
    property_type = forms.ChoiceField(
        choices=[('', 'أي نوع')] + list(Property.PROPERTY_TYPES),
        required=False,
        label='نوع العقار',
        widget=forms.Select(
            attrs={
                'class': 'w-full px-4 py-2 bg-midnight/50 border border-gold/20 text-champagne focus:border-gold focus:outline-none',
            }
        ),
    )


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ['name', 'email', 'phone', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'الاسم الكامل'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'البريد الإلكتروني'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'رقم الهاتف'
            }),
            'message': forms.Textarea(
                attrs={
                    'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                    'rows': 4,
                    'placeholder': 'اكتب رسالتك أو استفسارك هنا',
                }
            ),
        }


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'title',
            'description',
            'price',
            'area',
            'bedrooms',
            'bathrooms',
            'property_type',
            'city',
            'address',
            'is_for_rent',
            'is_published',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'عنوان مميز للعقار'
            }),
            'description': forms.Textarea(
                attrs={
                    'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                    'rows': 4,
                    'placeholder': 'وصف تفصيلي للعقار والمميزات القريبة',
                }
            ),
            'price': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'السعر بالعملة'
            }),
            'area': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'المساحة بالمتر المربع'
            }),
            'bedrooms': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'عدد غرف النوم'
            }),
            'bathrooms': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'عدد دورات المياه'
            }),
            'property_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne focus:border-gold focus:outline-none'
            }),
            'city': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'اسم المدينة'
            }),
            'address': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-midnight/50 border border-gold/20 text-champagne placeholder-pewter/50 focus:border-gold focus:outline-none',
                'placeholder': 'العنوان التفصيلي'
            }),
            'is_for_rent': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 bg-midnight/50 border-gold/20 text-gold focus:ring-gold'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 bg-midnight/50 border-gold/20 text-gold focus:ring-gold'
            }),
        }
