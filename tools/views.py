from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.http import JsonResponse
from django.views.generic import ListView, DetailView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import Tool, Category, Review, UserProfile
from .forms import ToolSubmissionForm, SearchForm, FilterForm, ReviewForm
from taggit.models import Tag
import json


def home(request):
    """Homepage with featured tools and categories"""
    featured_tools = Tool.objects.filter(is_featured=True, is_approved=True)[:6]
    categories = Category.objects.all()[:8]
    recent_tools = Tool.objects.filter(is_approved=True).order_by('-created_at')[:6]
    
    # Get popular tags
    popular_tags = Tag.objects.annotate(
        tool_count=Count('taggit_taggeditem_items')
    ).filter(tool_count__gt=0).order_by('-tool_count')[:10]
    
    context = {
        'featured_tools': featured_tools,
        'categories': categories,
        'recent_tools': recent_tools,
        'popular_tags': popular_tags,
        'search_form': SearchForm(),
    }
    return render(request, 'tools/home.html', context)


class ToolListView(ListView):
    """List all tools with filtering and pagination"""
    model = Tool
    template_name = 'tools/tool_list.html'
    context_object_name = 'tools'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Tool.objects.filter(is_approved=True).select_related('category', 'submitted_by')
        
        # Search functionality
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(short_description__icontains=search_query) |
                Q(tags__name__icontains=search_query)
            ).distinct()
        
        # Category filter
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Pricing filter
        pricing_model = self.request.GET.get('pricing_model')
        if pricing_model:
            queryset = queryset.filter(pricing_model=pricing_model)
        
        # Tag filter
        tag = self.request.GET.get('tag')
        if tag:
            queryset = queryset.filter(tags__name__icontains=tag)
        
        # Sorting
        sort = self.request.GET.get('sort', '-created_at')
        if sort in ['-created_at', '-views_count', 'name']:
            queryset = queryset.order_by(sort)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = SearchForm(initial={'q': self.request.GET.get('q', '')})
        context['filter_form'] = FilterForm(self.request.GET)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.request.GET.get('category')
        context['current_sort'] = self.request.GET.get('sort', '-created_at')
        return context


class ToolDetailView(DetailView):
    """Tool detail page with reviews"""
    model = Tool
    template_name = 'tools/tool_detail.html'
    context_object_name = 'tool'
    
    def get_queryset(self):
        return Tool.objects.filter(is_approved=True).select_related('category', 'submitted_by')
    
    def get_object(self):
        tool = super().get_object()
        # Increment view count
        tool.increment_views()
        return tool
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tool = self.get_object()
        
        # Get reviews
        reviews = Review.objects.filter(tool=tool, is_approved=True).select_related('user')
        context['reviews'] = reviews
        
        # Calculate average rating
        avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
        context['avg_rating'] = round(avg_rating, 1) if avg_rating else 0
        context['review_count'] = reviews.count()
        
        # Related tools
        context['related_tools'] = tool.get_related_tools()
        
        # Review form for authenticated users
        if self.request.user.is_authenticated:
            # Check if user already reviewed this tool
            existing_review = reviews.filter(user=self.request.user).first()
            if not existing_review:
                context['review_form'] = ReviewForm()
        
        return context


class CategoryDetailView(DetailView):
    """Category page with tools in that category"""
    model = Category
    template_name = 'tools/category_detail.html'
    context_object_name = 'category'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category = self.get_object()
        
        # Get tools in this category with pagination
        tools = Tool.objects.filter(
            category=category, 
            is_approved=True
        ).select_related('submitted_by')
        
        # Apply search and filters
        search_query = self.request.GET.get('q')
        if search_query:
            tools = tools.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(short_description__icontains=search_query)
            )
        
        paginator = Paginator(tools, 12)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context['tools'] = page_obj
        context['search_form'] = SearchForm(initial={'q': search_query or ''})
        
        return context


@login_required
def submit_tool(request):
    """Tool submission form for authenticated users"""
    if request.method == 'POST':
        form = ToolSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            tool = form.save(commit=False)
            tool.submitted_by = request.user
            tool.is_approved = False  # Requires admin approval
            tool.save()
            form.save_m2m()  # Save tags
            
            messages.success(
                request, 
                'Thank you! Your tool has been submitted for review. '
                'It will appear on the site once approved by our team.'
            )
            return redirect('tools:home')
    else:
        form = ToolSubmissionForm()
    
    return render(request, 'tools/submit_tool.html', {'form': form})


@login_required
def add_review(request, slug):
    """Add a review for a tool"""
    tool = get_object_or_404(Tool, slug=slug, is_approved=True)
    
    # Check if user already reviewed this tool
    existing_review = Review.objects.filter(tool=tool, user=request.user).first()
    if existing_review:
        messages.error(request, 'You have already reviewed this tool.')
        return redirect('tools:tool_detail', slug=slug)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.tool = tool
            review.user = request.user
            review.is_approved = False  # Requires moderation
            review.save()
            
            messages.success(request, 'Thank you! Your review has been submitted for moderation.')
            return redirect('tools:tool_detail', slug=slug)
    
    return redirect('tools:tool_detail', slug=slug)


@require_POST
@csrf_exempt
def increment_views(request, slug):
    """Increment the view count for a tool (AJAX)."""
    tool = get_object_or_404(Tool, slug=slug, is_approved=True)
    tool.increment_views()
    return JsonResponse({'status': 'ok', 'views': tool.views_count})


def search_tools(request):
    """AJAX search endpoint"""
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    tools = Tool.objects.filter(
        Q(name__icontains=query) | Q(short_description__icontains=query),
        is_approved=True
    )[:5]
    
    results = [{
        'name': tool.name,
        'slug': tool.slug,
        'category': tool.category.name,
        'logo': tool.logo.url if tool.logo else None,
    } for tool in tools]
    
    return JsonResponse({'results': results})


def categories_list(request):
    """List all categories"""
    categories = Category.objects.annotate(
        tool_count=Count('tools', filter=Q(tools__is_approved=True))
    ).filter(tool_count__gt=0)
    
    return render(request, 'tools/categories.html', {
        'categories': categories
    })


def tags_list(request):
    """List all popular tags"""
    tags = Tag.objects.annotate(
        tool_count=Count('taggit_taggeditem_items')
    ).filter(tool_count__gt=0).order_by('-tool_count')
    
    return render(request, 'tools/tags.html', {
        'tags': tags
    })


def tag_detail(request, tag_name):
    """Tools filtered by tag"""
    tools = Tool.objects.filter(
        tags__name__icontains=tag_name,
        is_approved=True
    ).select_related('category', 'submitted_by')
    
    paginator = Paginator(tools, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'tools/tag_detail.html', {
        'tools': page_obj,
        'tag_name': tag_name,
        'search_form': SearchForm(),
    })
