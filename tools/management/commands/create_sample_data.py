from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tools.models import Category, Tool

class Command(BaseCommand):
    help = 'Create sample data for testing'

    def handle(self, *args, **options):
        # Create sample categories
        categories_data = [
            {
                'name': 'Machine Learning', 
                'slug': 'machine-learning',
                'description': 'Tools for building and deploying ML models',
                'icon': 'fas fa-brain'
            },
            {
                'name': 'Natural Language Processing', 
                'slug': 'nlp',
                'description': 'Text analysis and language understanding tools',
                'icon': 'fas fa-comments'
            },
            {
                'name': 'Computer Vision', 
                'slug': 'computer-vision',
                'description': 'Image and video analysis tools',
                'icon': 'fas fa-eye'
            },
            {
                'name': 'Automation', 
                'slug': 'automation',
                'description': 'Workflow and process automation tools',
                'icon': 'fas fa-cogs'
            },
            {
                'name': 'Data Analysis', 
                'slug': 'data-analysis',
                'description': 'Tools for analyzing and visualizing data',
                'icon': 'fas fa-chart-bar'
            },
            {
                'name': 'Content Generation', 
                'slug': 'content-generation',
                'description': 'AI-powered content creation tools',
                'icon': 'fas fa-pen-alt'
            }
        ]

        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Get or create sample user
        user, created = User.objects.get_or_create(
            username='sample_user',
            defaults={
                'email': 'sample@example.com',
                'first_name': 'Sample',
                'last_name': 'User'
            }
        )

        # Create sample tools
        tools_data = [
            {
                'name': 'OpenAI GPT-4',
                'slug': 'openai-gpt-4',
                'short_description': 'Advanced language model for text generation and understanding',
                'description': 'GPT-4 is a large multimodal model that can accept image and text inputs and produce text outputs. It exhibits human-level performance on various professional and academic benchmarks.',
                'category_slug': 'nlp',
                'website_url': 'https://openai.com/gpt-4',
                'pricing_model': 'paid',
                'pricing_details': '$0.03 per 1K tokens',
                'is_featured': True,
                'is_approved': True,
                'tags': ['language-model', 'text-generation', 'ai', 'openai']
            },
            {
                'name': 'TensorFlow',
                'slug': 'tensorflow',
                'short_description': 'Open-source machine learning framework',
                'description': 'TensorFlow is an end-to-end open source platform for machine learning. It has a comprehensive, flexible ecosystem of tools, libraries and community resources.',
                'category_slug': 'machine-learning',
                'website_url': 'https://www.tensorflow.org',
                'pricing_model': 'free',
                'pricing_details': 'Open source',
                'is_featured': True,
                'is_approved': True,
                'tags': ['machine-learning', 'deep-learning', 'framework', 'google']
            },
            {
                'name': 'OpenCV',
                'slug': 'opencv',
                'short_description': 'Open source computer vision library',
                'description': 'OpenCV (Open Source Computer Vision Library) is a library of programming functions mainly aimed at real-time computer vision.',
                'category_slug': 'computer-vision',
                'website_url': 'https://opencv.org',
                'pricing_model': 'free',
                'pricing_details': 'Open source',
                'is_featured': False,
                'is_approved': True,
                'tags': ['computer-vision', 'image-processing', 'opencv']
            },
            {
                'name': 'Zapier',
                'slug': 'zapier',
                'short_description': 'Workflow automation platform',
                'description': 'Zapier lets you connect the apps you use most to automate repetitive tasks without coding or relying on developers.',
                'category_slug': 'automation',
                'website_url': 'https://zapier.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, paid plans from $19.99/month',
                'is_featured': True,
                'is_approved': True,
                'tags': ['automation', 'workflow', 'integration', 'no-code']
            },
            {
                'name': 'Tableau',
                'slug': 'tableau',
                'short_description': 'Data visualization and business intelligence platform',
                'description': 'Tableau helps people and organizations be more data-driven with visual analytics software that makes it easier to explore and manage data.',
                'category_slug': 'data-analysis',
                'website_url': 'https://www.tableau.com',
                'pricing_model': 'subscription',
                'pricing_details': '$15 per user per month',
                'is_featured': False,
                'is_approved': True,
                'tags': ['data-visualization', 'business-intelligence', 'analytics']
            },
            {
                'name': 'Copy.ai',
                'slug': 'copy-ai',
                'short_description': 'AI-powered copywriting tool',
                'description': 'Copy.ai is an AI-powered copywriter that generates high-quality copy for your business in seconds.',
                'category_slug': 'content-generation',
                'website_url': 'https://www.copy.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier with 2,000 words/month, paid plans from $35/month',
                'is_featured': True,
                'is_approved': True,
                'tags': ['copywriting', 'content-generation', 'marketing', 'ai-writing']
            }
        ]

        for tool_data in tools_data:
            category = Category.objects.get(slug=tool_data['category_slug'])
            tags = tool_data.pop('tags')
            category_slug = tool_data.pop('category_slug')
            
            tool, created = Tool.objects.get_or_create(
                slug=tool_data['slug'],
                defaults={
                    **tool_data,
                    'category': category,
                    'submitted_by': user
                }
            )
            
            if created:
                # Add tags
                for tag_name in tags:
                    tool.tags.add(tag_name)
                self.stdout.write(f'Created tool: {tool.name}')

        self.stdout.write(
            self.style.SUCCESS('Successfully created sample data!')
        )
