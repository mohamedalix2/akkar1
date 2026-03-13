from django.conf import settings
from django.db import models
from django.utils.text import slugify
from django.urls import reverse


class Agent(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='agent_profile',
        blank=True,
        null=True,
    )
    name = models.CharField(max_length=150)
    photo = models.ImageField(upload_to='agents/', blank=True, null=True)
    phone = models.CharField(max_length=20)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating', 'name']

    def __str__(self) -> str:
        return self.name


class Property(models.Model):
    PROPERTY_TYPES = [
        ('apartment', 'Apartment'),
        ('villa', 'Villa'),
        ('house', 'House'),
        ('office', 'Office'),
        ('land', 'Land'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    area = models.PositiveIntegerField(help_text='Area in m²')
    bedrooms = models.PositiveIntegerField(default=1)
    bathrooms = models.PositiveIntegerField(default=1)
    property_type = models.CharField(max_length=50, choices=PROPERTY_TYPES)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    is_for_rent = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    agent = models.ForeignKey(
        Agent, on_delete=models.SET_NULL, related_name='properties', null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            import uuid
            # For Arabic/English titles, create a usable slug
            base_slug = slugify(self.title)
            if not base_slug:  # Arabic text slugify returns empty
                base_slug = self.title.replace(' ', '-')[:50]
            slug = base_slug
            counter = 1
            while Property.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            if not slug or slug == '-':  # Fallback to UUID
                slug = uuid.uuid4().hex[:8]
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('listings:property_detail', kwargs={'slug': self.slug})


class PropertyImage(models.Model):
    property = models.ForeignKey(
        Property, on_delete=models.CASCADE, related_name='images'
    )
    image = models.ImageField(upload_to='properties/')
    alt_text = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:
        return f'Image for {self.property.title}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Optional: basic compression if Pillow is installed
        try:
            from PIL import Image
        except Exception:
            return
        if self.image:
            img_path = self.image.path
            try:
                img = Image.open(img_path)
                img.save(img_path, optimize=True, quality=75)
            except Exception:
                # If compression fails, keep original image
                pass


class Inquiry(models.Model):
    property = models.ForeignKey(
        Property, on_delete=models.CASCADE, related_name='inquiries'
    )
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'Inquiry for {self.property.title} by {self.name}'

