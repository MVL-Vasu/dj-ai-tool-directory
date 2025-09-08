from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tools.models import Tool, Category, ToolFAQ
from django.utils import timezone
import cloudinary.uploader
import requests
from PIL import Image
from io import BytesIO
import os
import tempfile


class Command(BaseCommand):
    help = 'Add top 10 AI tools with comprehensive data structure'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be added without actually adding',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        # Get or create admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@aitools.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        
        def upload_logo_to_cloudinary(tool_name, logo_url):
            """Upload a logo to Cloudinary and return the public_id"""
            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                response = requests.get(logo_url, timeout=10, headers=headers)
                response.raise_for_status()
                
                with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                    img = Image.open(BytesIO(response.content))
                    
                    if img.mode in ('RGBA', 'LA', 'P'):
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    
                    img.thumbnail((400, 400), Image.Resampling.LANCZOS)
                    img.save(temp_file.name, 'PNG', optimize=True, quality=85)
                    temp_file_path = temp_file.name
                
                try:
                    upload_result = cloudinary.uploader.upload(
                        temp_file_path,
                        folder='ai_tools_directory/tool_logos',
                        public_id=f"{tool_name.lower().replace(' ', '_').replace('.', '')}_logo",
                        overwrite=True,
                        transformation={'width': 400, 'height': 400, 'crop': 'limit', 'quality': 'auto:good'}
                    )
                    return upload_result['public_id']
                finally:
                    if os.path.exists(temp_file_path):
                        os.unlink(temp_file_path)
                        
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Failed to upload logo for {tool_name}: {e}'))
                return None

        # Create categories
        categories_data = [
            {'name': 'Text & Writing', 'icon': 'fas fa-pen', 'description': 'AI tools for text generation, writing assistance, and content creation'},
            {'name': 'Image Generation', 'icon': 'fas fa-image', 'description': 'AI tools for creating and editing images'},
            {'name': 'Video & Animation', 'icon': 'fas fa-video', 'description': 'AI tools for video creation, editing, and animation'},
            {'name': 'Voice & Audio', 'icon': 'fas fa-microphone', 'description': 'AI tools for voice synthesis, audio processing, and music generation'},
            {'name': 'Code & Development', 'icon': 'fas fa-code', 'description': 'AI tools for coding assistance, development, and programming'},
            {'name': 'Business & Productivity', 'icon': 'fas fa-briefcase', 'description': 'AI tools for business automation, productivity, and workflow optimization'},
            {'name': 'Design & Creative', 'icon': 'fas fa-paint-brush', 'description': 'AI tools for design, creative work, and artistic creation'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'icon': cat_data['icon'], 'description': cat_data['description']}
            )
            categories[cat_data['name']] = category
            if created and not dry_run:
                self.stdout.write(f'Created category: {category.name}')

        # Top 10 AI Tools with comprehensive data
        tools_data = [
            {
                'name': 'ChatGPT',
                'tagline': 'Conversational AI that understands and generates human-like text',
                'short_description': 'Advanced conversational AI for text generation, question answering, and creative writing.',
                'description': 'ChatGPT is a state-of-the-art language model developed by OpenAI that can engage in human-like conversations, answer questions, write creative content, help with coding, and assist with various text-based tasks. It uses advanced transformer architecture to understand context and generate coherent, relevant responses across multiple domains and languages.',
                'website_url': 'https://chat.openai.com',
                'api_url': 'https://platform.openai.com/docs',
                'twitter_url': 'https://twitter.com/openai',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available with usage limits. ChatGPT Plus at $20/month for unlimited access and priority during peak times. Enterprise plans available.',
                'free_plan_available': True,
                'monthly_visits': 1800000000,
                'key_features': [
                    'Natural language conversations',
                    'Code generation and debugging',
                    'Creative writing assistance',
                    'Multi-language support',
                    'Context-aware responses',
                    'Integration with various platforms'
                ],
                'pros': [
                    'Highly accurate and contextual responses',
                    'Supports multiple languages',
                    'Excellent for creative and technical writing',
                    'Regular updates and improvements',
                    'Strong reasoning capabilities'
                ],
                'cons': [
                    'Can occasionally generate incorrect information',
                    'Limited knowledge cutoff date',
                    'Free tier has usage restrictions',
                    'Response time can vary during peak hours'
                ],
                'use_cases': [
                    'Content creation and copywriting',
                    'Code development and debugging',
                    'Research and analysis',
                    'Educational tutoring',
                    'Customer support automation',
                    'Creative writing and storytelling'
                ],
                'target_audience': [
                    'Content creators and writers',
                    'Developers and programmers',
                    'Students and educators',
                    'Business professionals',
                    'Researchers and analysts'
                ],
                'supported_platforms': ['Web', 'Mobile App', 'API'],
                'languages_supported': ['English', 'Spanish', 'French', 'German', 'Chinese', 'Japanese', '50+ languages'],
                'logo_url': 'https://cdn.oaistatic.com/_next/static/media/apple-touch-icon.82af6fe1.png',
                'is_featured': True,
                'is_trending': True,
                'faqs': [
                    {
                        'question': 'What is ChatGPT and how does it work?',
                        'answer': 'ChatGPT is an AI chatbot developed by OpenAI that uses advanced machine learning to generate human-like text responses. It works by processing your input and generating contextually relevant responses based on its training data.'
                    },
                    {
                        'question': 'Is ChatGPT free to use?',
                        'answer': 'Yes, ChatGPT offers a free tier with some limitations. For unlimited access and additional features, you can subscribe to ChatGPT Plus for $20/month.'
                    },
                    {
                        'question': 'Can ChatGPT help with coding?',
                        'answer': 'Absolutely! ChatGPT can help with coding by generating code, debugging existing code, explaining programming concepts, and assisting with various programming languages and frameworks.'
                    }
                ]
            },
            
            {
                'name': 'DALL-E 3',
                'tagline': 'Create stunning images from text descriptions with advanced AI',
                'short_description': 'OpenAI\'s most advanced text-to-image generator for creating detailed and creative visuals.',
                'description': 'DALL-E 3 represents the cutting edge of AI image generation technology. It can create highly detailed, creative images from natural language descriptions, understanding nuance, context, and artistic styles. Perfect for designers, marketers, and creators who need unique visual content.',
                'website_url': 'https://openai.com/dall-e-3',
                'api_url': 'https://platform.openai.com/docs/guides/images',
                'twitter_url': 'https://twitter.com/openai',
                'category': 'Image Generation',
                'pricing_model': 'paid',
                'pricing_details': 'Pay-per-use model: $0.040 per image (1024×1024), $0.080 per image (1792×1024 or 1024×1792). Available through ChatGPT Plus and API.',
                'free_plan_available': False,
                'free_trial_days': 7,
                'monthly_visits': 150000000,
                'key_features': [
                    'Text-to-image generation',
                    'Multiple resolution options',
                    'Advanced prompt understanding',
                    'Artistic style adaptation',
                    'High-quality output',
                    'Commercial usage rights'
                ],
                'pros': [
                    'Exceptional image quality and detail',
                    'Excellent prompt understanding',
                    'Consistent and reliable results',
                    'Commercial usage allowed',
                    'Integration with ChatGPT'
                ],
                'cons': [
                    'No free tier available',
                    'Usage-based pricing can get expensive',
                    'Limited customization options',
                    'Content policy restrictions'
                ],
                'use_cases': [
                    'Marketing and advertising visuals',
                    'Social media content creation',
                    'Book and article illustrations',
                    'Concept art and design',
                    'Educational materials',
                    'Personal creative projects'
                ],
                'target_audience': [
                    'Graphic designers',
                    'Digital marketers',
                    'Content creators',
                    'Publishers and authors',
                    'Creative professionals'
                ],
                'supported_platforms': ['Web', 'API', 'ChatGPT Integration'],
                'languages_supported': ['English', 'Major world languages'],
                'logo_url': 'https://cdn.oaistatic.com/_next/static/media/apple-touch-icon.82af6fe1.png',
                'is_featured': True,
                'is_trending': True,
                'faqs': [
                    {
                        'question': 'What makes DALL-E 3 different from other image generators?',
                        'answer': 'DALL-E 3 offers superior prompt understanding, higher image quality, and better consistency compared to other generators. It can understand complex descriptions and generate highly detailed images that closely match your vision.'
                    },
                    {
                        'question': 'Can I use DALL-E 3 images commercially?',
                        'answer': 'Yes, you have full rights to use, modify, and commercialize images generated with DALL-E 3, including for commercial purposes, without needing to credit OpenAI.'
                    }
                ]
            },
            
            {
                'name': 'Midjourney',
                'tagline': 'AI art generator for imaginative and artistic image creation',
                'short_description': 'Create stunning, artistic images from text prompts with Midjourney\'s unique AI art style.',
                'description': 'Midjourney is renowned for producing highly artistic, imaginative, and visually striking images with a distinctive aesthetic style. It excels at creating concept art, illustrations, and creative visuals that have an artistic flair, making it popular among artists, designers, and creative professionals.',
                'website_url': 'https://midjourney.com',
                'category': 'Image Generation',
                'pricing_model': 'subscription',
                'pricing_details': 'Basic Plan: $10/month (200 images), Standard: $30/month (unlimited relaxed + 15h fast), Pro: $60/month (unlimited relaxed + 30h fast), Mega: $120/month (unlimited relaxed + 60h fast)',
                'free_plan_available': False,
                'free_trial_days': 0,
                'monthly_visits': 85000000,
                'key_features': [
                    'Artistic AI image generation',
                    'Discord-based interface',
                    'Multiple aspect ratios',
                    'Style variations and remixes',
                    'Upscaling capabilities',
                    'Community gallery'
                ],
                'pros': [
                    'Unique artistic style and quality',
                    'Strong community and inspiration',
                    'Excellent for concept art',
                    'Regular model updates',
                    'Great artistic interpretation'
                ],
                'cons': [
                    'No free tier available',
                    'Discord-only interface can be confusing',
                    'Limited text rendering in images',
                    'Queue times during peak usage'
                ],
                'use_cases': [
                    'Concept art and illustrations',
                    'Creative visual content',
                    'Art inspiration and exploration',
                    'Book covers and posters',
                    'Digital art creation',
                    'Fantasy and sci-fi artwork'
                ],
                'target_audience': [
                    'Digital artists',
                    'Concept designers',
                    'Creative professionals',
                    'Game developers',
                    'Publishers'
                ],
                'supported_platforms': ['Discord', 'Web Interface (Beta)'],
                'languages_supported': ['English', 'Basic support for other languages'],
                'logo_url': 'https://via.placeholder.com/400x400/5865F2/FFFFFF?text=MJ',
                'is_featured': True,
                'faqs': [
                    {
                        'question': 'How does Midjourney work?',
                        'answer': 'Midjourney works through Discord. You join their Discord server, use commands like /imagine followed by your text prompt, and the AI generates artistic images based on your description.'
                    },
                    {
                        'question': 'Do I own the rights to Midjourney images?',
                        'answer': 'With a paid subscription, you own the rights to use your generated images commercially. Free trial images have more restricted usage rights.'
                    }
                ]
            },
            
            {
                'name': 'GitHub Copilot',
                'tagline': 'Your AI pair programmer for faster and smarter coding',
                'short_description': 'AI-powered code completion and generation tool that helps developers write code faster.',
                'description': 'GitHub Copilot is an AI coding assistant that provides intelligent code completions, suggestions, and entire function generations. Trained on billions of lines of public code, it understands context and helps developers write better code faster across dozens of programming languages.',
                'website_url': 'https://github.com/features/copilot',
                'api_url': 'https://docs.github.com/en/copilot',
                'github_url': 'https://github.com/github/copilot',
                'category': 'Code & Development',
                'pricing_model': 'subscription',
                'pricing_details': 'Individual: $10/month or $100/year. Business: $19/user/month. Enterprise: $39/user/month. Free for verified students and open source maintainers.',
                'free_plan_available': True,
                'free_trial_days': 30,
                'monthly_visits': 45000000,
                'key_features': [
                    'Real-time code suggestions',
                    'Multi-language support',
                    'Context-aware completions',
                    'IDE integration',
                    'Code explanation and documentation',
                    'Security vulnerability detection'
                ],
                'pros': [
                    'Significantly speeds up coding',
                    'Excellent IDE integration',
                    'Supports many programming languages',
                    'Learns from your coding style',
                    'Great for boilerplate code'
                ],
                'cons': [
                    'Subscription required for full features',
                    'May suggest outdated patterns',
                    'Can create dependency on AI assistance',
                    'Occasional irrelevant suggestions'
                ],
                'use_cases': [
                    'Code completion and generation',
                    'Learning new programming languages',
                    'Writing boilerplate code',
                    'Code documentation',
                    'Debugging assistance',
                    'API integration'
                ],
                'target_audience': [
                    'Software developers',
                    'Programming students',
                    'DevOps engineers',
                    'Data scientists',
                    'Web developers'
                ],
                'supported_platforms': ['VS Code', 'Visual Studio', 'JetBrains IDEs', 'Neovim', 'Emacs'],
                'languages_supported': ['Python', 'JavaScript', 'TypeScript', 'Ruby', 'Go', 'C#', 'C++', '70+ languages'],
                'logo_url': 'https://github.com/favicon.ico',
                'is_featured': True,
                'faqs': [
                    {
                        'question': 'What programming languages does GitHub Copilot support?',
                        'answer': 'GitHub Copilot supports dozens of programming languages, with the best performance in Python, JavaScript, TypeScript, Ruby, and Go. It also works well with C++, C#, Java, PHP, and many others.'
                    },
                    {
                        'question': 'Is GitHub Copilot free?',
                        'answer': 'GitHub Copilot offers a free plan for verified students and maintainers of popular open source projects. For others, it costs $10/month for individuals with a 30-day free trial.'
                    }
                ]
            },

            {
                'name': 'Notion AI',
                'tagline': 'AI-powered workspace for writing, planning, and organizing',
                'short_description': 'AI assistant integrated into Notion for enhanced productivity and content creation.',
                'description': 'Notion AI brings powerful artificial intelligence capabilities directly into your Notion workspace. It helps with writing, brainstorming, editing, summarizing, and translating content within your notes and documents, making your workspace more productive and intelligent.',
                'website_url': 'https://www.notion.so/product/ai',
                'api_url': 'https://developers.notion.com',
                'category': 'Business & Productivity',
                'pricing_model': 'paid',
                'pricing_details': 'AI add-on: $10/month per member (in addition to Notion subscription). Includes unlimited AI usage for writing, editing, and content generation.',
                'free_plan_available': False,
                'free_trial_days': 14,
                'monthly_visits': 120000000,
                'key_features': [
                    'AI writing assistance',
                    'Content summarization',
                    'Language translation',
                    'Brainstorming support',
                    'Table data analysis',
                    'Template generation'
                ],
                'pros': [
                    'Seamlessly integrated with Notion',
                    'Great for content creation',
                    'Helps organize and structure thoughts',
                    'Unlimited usage with subscription',
                    'Multiple AI functions in one tool'
                ],
                'cons': [
                    'Requires existing Notion subscription',
                    'Additional monthly cost',
                    'Limited to Notion ecosystem',
                    'No standalone version'
                ],
                'use_cases': [
                    'Note-taking and organization',
                    'Content creation and editing',
                    'Meeting notes and summaries',
                    'Project planning',
                    'Knowledge management',
                    'Team collaboration'
                ],
                'target_audience': [
                    'Knowledge workers',
                    'Content creators',
                    'Project managers',
                    'Students and researchers',
                    'Small teams and startups'
                ],
                'supported_platforms': ['Web', 'Desktop App', 'Mobile App'],
                'languages_supported': ['English', 'Spanish', 'French', 'German', 'Japanese', 'Korean', '10+ languages'],
                'logo_url': 'https://www.notion.so/images/favicon.ico',
                'is_featured': True,
                'faqs': [
                    {
                        'question': 'Do I need a Notion subscription to use Notion AI?',
                        'answer': 'Yes, Notion AI is an add-on feature that requires an existing Notion subscription. It costs an additional $10/month per member on top of your regular Notion plan.'
                    },
                    {
                        'question': 'What can Notion AI help me with?',
                        'answer': 'Notion AI can help with writing, editing, summarizing content, brainstorming ideas, translating text, analyzing data in tables, and generating various types of content within your Notion workspace.'
                    }
                ]
            }
        ]
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN - The following tools would be added:'))
            for tool_data in tools_data:
                self.stdout.write(f"- {tool_data['name']} ({tool_data['category']})")
            return
        
        tools_added = 0
        
        for tool_data in tools_data:
            if Tool.objects.filter(name=tool_data['name']).exists():
                self.stdout.write(self.style.WARNING(f'Tool "{tool_data["name"]}" already exists. Skipping.'))
                continue
            
            # Get category
            category = categories[tool_data['category']]
            
            # Upload logo
            logo_cloudinary_id = None
            if 'logo_url' in tool_data:
                self.stdout.write(f'Uploading logo for {tool_data["name"]}...')
                logo_cloudinary_id = upload_logo_to_cloudinary(tool_data['name'], tool_data['logo_url'])
            
            # Create the tool
            tool = Tool.objects.create(
                name=tool_data['name'],
                tagline=tool_data['tagline'],
                description=tool_data['description'],
                short_description=tool_data['short_description'],
                website_url=tool_data['website_url'],
                api_url=tool_data.get('api_url', ''),
                github_url=tool_data.get('github_url', ''),
                twitter_url=tool_data.get('twitter_url', ''),
                category=category,
                pricing_model=tool_data['pricing_model'],
                pricing_details=tool_data['pricing_details'],
                free_plan_available=tool_data.get('free_plan_available', False),
                free_trial_days=tool_data.get('free_trial_days'),
                monthly_visits=tool_data.get('monthly_visits'),
                key_features=tool_data.get('key_features', []),
                pros=tool_data.get('pros', []),
                cons=tool_data.get('cons', []),
                use_cases=tool_data.get('use_cases', []),
                target_audience=tool_data.get('target_audience', []),
                supported_platforms=tool_data.get('supported_platforms', []),
                languages_supported=tool_data.get('languages_supported', []),
                submitted_by=admin_user,
                approved_by=admin_user,
                is_approved=True,
                is_featured=tool_data.get('is_featured', False),
                is_trending=tool_data.get('is_trending', False),
                approved_at=timezone.now()
            )
            
            # Add logo if uploaded
            if logo_cloudinary_id:
                tool.logo = logo_cloudinary_id
                tool.save(update_fields=['logo'])
            
            # Add tags
            if 'tags' in tool_data:
                tag_list = [tag.strip() for tag in tool_data['tags'].split(',')]
                tool.tags.add(*tag_list)
            
            # Add FAQs
            if 'faqs' in tool_data:
                for i, faq_data in enumerate(tool_data['faqs']):
                    ToolFAQ.objects.create(
                        tool=tool,
                        question=faq_data['question'],
                        answer=faq_data['answer'],
                        order=i + 1
                    )
            
            tools_added += 1
            self.stdout.write(self.style.SUCCESS(f'✓ Added tool: {tool_data["name"]}'))
        
        self.stdout.write(
            self.style.SUCCESS(f'\n🎉 Completed! Added {tools_added} comprehensive AI tools with enhanced structure.')
        )
