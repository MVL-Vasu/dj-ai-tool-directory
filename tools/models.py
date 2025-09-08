from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify
from taggit.managers import TaggableManager
from cloudinary.models import CloudinaryField
from PIL import Image
import os


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Categories'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('tools:category_detail', kwargs={'slug': self.slug})
    
    def get_tools_count(self):
        return self.tools.filter(is_approved=True).count()


class Tool(models.Model):
    # Basic Information
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    tagline = models.CharField(max_length=150, help_text="Short catchy tagline", default="AI-powered tool")
    description = models.TextField()
    short_description = models.CharField(max_length=300, help_text="Brief description for cards")
    
    # Categorization
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='tools')
    tags = TaggableManager()
    
    # Media
    logo = CloudinaryField('image', blank=True, null=True, 
                            folder='ai_tools_directory/tool_logos',
                            transformation={'width': 400, 'height': 400, 'crop': 'limit', 'quality': 'auto:good'})
    
    # UI Screenshots (multiple images)
    screenshot_1 = CloudinaryField('image', blank=True, null=True,
                                 folder='ai_tools_directory/screenshots',
                                 transformation={'width': 1200, 'height': 800, 'crop': 'limit', 'quality': 'auto:good'})
    screenshot_2 = CloudinaryField('image', blank=True, null=True,
                                 folder='ai_tools_directory/screenshots',
                                 transformation={'width': 1200, 'height': 800, 'crop': 'limit', 'quality': 'auto:good'})
    screenshot_3 = CloudinaryField('image', blank=True, null=True,
                                 folder='ai_tools_directory/screenshots',
                                 transformation={'width': 1200, 'height': 800, 'crop': 'limit', 'quality': 'auto:good'})
    
    # URLs and Links
    website_url = models.URLField()
    api_url = models.URLField(blank=True, help_text="API documentation URL if available")
    github_url = models.URLField(blank=True, help_text="GitHub repository URL if available")
    twitter_url = models.URLField(blank=True, help_text="Twitter/X profile URL")
    
    # Pricing Information
    pricing_model = models.CharField(
        max_length=20,
        choices=[
            ('free', 'Free'),
            ('freemium', 'Freemium'),
            ('paid', 'Paid'),
            ('subscription', 'Subscription'),
            ('one_time', 'One-time Purchase'),
        ],
        default='freemium'
    )
    pricing_details = models.TextField(blank=True, help_text="Detailed pricing information")
    free_plan_available = models.BooleanField(default=False)
    free_trial_days = models.PositiveIntegerField(null=True, blank=True, help_text="Free trial period in days")
    
    # Features
    key_features = models.JSONField(
        default=list,
        help_text="List of key features as JSON array",
        blank=True
    )
    
    # Pros and Cons
    pros = models.JSONField(
        default=list,
        help_text="List of pros as JSON array",
        blank=True
    )
    cons = models.JSONField(
        default=list,
        help_text="List of cons as JSON array", 
        blank=True
    )
    
    # Use Cases
    use_cases = models.JSONField(
        default=list,
        help_text="List of use cases as JSON array",
        blank=True
    )
    
    # Target Audience
    target_audience = models.JSONField(
        default=list,
        help_text="List of target audiences as JSON array",
        blank=True
    )
    
    # Technical Information
    supported_platforms = models.JSONField(
        default=list,
        help_text="List of supported platforms (Web, iOS, Android, Desktop, etc.)",
        blank=True
    )
    languages_supported = models.JSONField(
        default=list,
        help_text="List of supported languages",
        blank=True
    )
    
    # Traffic and Performance Metrics
    monthly_visits = models.PositiveIntegerField(null=True, blank=True, help_text="Estimated monthly website visits")
    alexa_rank = models.PositiveIntegerField(null=True, blank=True, help_text="Alexa ranking if available")
    
    # Status and Moderation
    is_featured = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    
    # Administrative
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_tools')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_tools')
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_approved', 'is_featured']),
            models.Index(fields=['category', 'is_approved']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        
        # Cloudinary handles image processing automatically
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('tools:tool_detail', kwargs={'slug': self.slug})
    
    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])
    
    def get_related_tools(self, limit=4):
        return Tool.objects.filter(
            category=self.category,
            is_approved=True
        ).exclude(id=self.id)[:limit]


class Review(models.Model):
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]
    
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['tool', 'user']
    
    def __str__(self):
        return f'{self.user.username} - {self.tool.name} ({self.rating} stars)'


class ToolFAQ(models.Model):
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=300)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0, help_text="Display order")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order', 'created_at']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'
    
    def __str__(self):
        return f'{self.tool.name} - {self.question}'


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    avatar = CloudinaryField('image', blank=True, null=True,
                             folder='ai_tools_directory/avatars',
                             transformation={'width': 200, 'height': 200, 'crop': 'fill', 'gravity': 'face', 'quality': 'auto:good'})
    website = models.URLField(blank=True)
    twitter_handle = models.CharField(max_length=50, blank=True)
    github_username = models.CharField(max_length=50, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.user.username} Profile'
    
    def save(self, *args, **kwargs):
        # Cloudinary handles image processing automatically
        super().save(*args, **kwargs)
