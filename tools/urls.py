from django.urls import path
from . import views

app_name = 'tools'

urlpatterns = [
    # Home and main pages
    path('', views.home, name='home'),
    path('tools/', views.ToolListView.as_view(), name='tool_list'),
    path('tool/<slug:slug>/', views.ToolDetailView.as_view(), name='tool_detail'),
    
    # Categories
    path('categories/', views.categories_list, name='categories'),
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    
    # Tags
    path('tags/', views.tags_list, name='tags'),
    path('tag/<str:tag_name>/', views.tag_detail, name='tag_detail'),
    
    # Tool submission and reviews
    path('submit/', views.submit_tool, name='submit_tool'),
    path('tool/<slug:slug>/review/', views.add_review, name='add_review'),
    
    # AJAX endpoints
    path('api/search/', views.search_tools, name='search_tools'),
    path('tool/<slug:slug>/increment-views/', views.increment_views, name='increment_views'),
]
