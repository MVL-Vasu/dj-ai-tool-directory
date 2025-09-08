from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Tool, Review, UserProfile, ToolFAQ


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'get_tools_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    
    def get_tools_count(self, obj):
        return obj.get_tools_count()
    get_tools_count.short_description = 'Tools Count'


class ToolFAQInline(admin.TabularInline):
    model = ToolFAQ
    extra = 1
    fields = ['question', 'answer', 'order']
    ordering = ['order']


@admin.register(Tool)
class ToolAdmin(admin.ModelAdmin):
    list_display = ['name', 'logo_preview', 'category', 'pricing_model', 'is_featured', 'is_approved', 'is_trending', 'monthly_visits', 'created_at']
    list_filter = ['is_featured', 'is_approved', 'is_trending', 'category', 'pricing_model', 'free_plan_available', 'created_at']
    search_fields = ['name', 'description', 'short_description', 'tagline']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['logo_preview', 'screenshot_previews', 'views_count', 'likes_count', 'created_at', 'updated_at']
    list_editable = ['is_featured', 'is_approved', 'is_trending']
    inlines = [ToolFAQInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'tagline', 'short_description', 'description', 'category')
        }),
        ('Media', {
            'fields': ('logo', 'logo_preview', 'screenshot_1', 'screenshot_2', 'screenshot_3', 'screenshot_previews')
        }),
        ('URLs & Links', {
            'fields': ('website_url', 'api_url', 'github_url', 'twitter_url')
        }),
        ('Pricing Information', {
            'fields': ('pricing_model', 'pricing_details', 'free_plan_available', 'free_trial_days')
        }),
        ('Features & Details', {
            'fields': ('key_features', 'pros', 'cons', 'use_cases', 'target_audience'),
            'classes': ('collapse',)
        }),
        ('Technical Information', {
            'fields': ('supported_platforms', 'languages_supported'),
            'classes': ('collapse',)
        }),
        ('Analytics & Performance', {
            'fields': ('monthly_visits', 'alexa_rank'),
            'classes': ('collapse',)
        }),
        ('Status & Moderation', {
            'fields': ('is_featured', 'is_approved', 'is_trending', 'submitted_by', 'approved_by', 'approved_at')
        }),
        ('Statistics', {
            'fields': ('views_count', 'likes_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def logo_preview(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: contain; border-radius: 4px;" />',
                obj.logo.url
            )
        return "No logo"
    logo_preview.short_description = 'Logo'
    
    def screenshot_previews(self, obj):
        previews = []
        for i in range(1, 4):
            screenshot = getattr(obj, f'screenshot_{i}')
            if screenshot:
                previews.append(
                    f'<img src="{screenshot.url}" style="width: 80px; height: 60px; object-fit: cover; border-radius: 4px; margin-right: 5px;" />'
                )
        return format_html(''.join(previews)) if previews else "No screenshots"
    screenshot_previews.short_description = 'Screenshots'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category', 'submitted_by')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'tool', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['tool__name', 'user__username', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_approved']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('tool', 'user')


@admin.register(ToolFAQ)
class ToolFAQAdmin(admin.ModelAdmin):
    list_display = ['tool', 'question', 'order', 'created_at']
    list_filter = ['tool__category', 'created_at']
    search_fields = ['tool__name', 'question', 'answer']
    list_editable = ['order']
    ordering = ['tool__name', 'order']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('tool')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'avatar_preview', 'is_verified', 'website', 'created_at']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['user__username', 'user__email', 'bio']
    readonly_fields = ['avatar_preview', 'created_at']
    list_editable = ['is_verified']
    
    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; object-fit: cover; border-radius: 50%;" />',
                obj.avatar.url
            )
        return "No avatar"
    avatar_preview.short_description = 'Avatar'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
