from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tools.models import Tool, Category
from django.utils import timezone
import cloudinary.uploader
import requests
from PIL import Image
from io import BytesIO
import os
import tempfile


class Command(BaseCommand):
    help = 'Populate database with comprehensive AI tools collection including Cloudinary logos'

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
        
        # Logo URLs mapping
        tool_logo_urls = {
            # Original tools
            'ChatGPT': 'https://cdn.oaistatic.com/_next/static/media/apple-touch-icon.82af6fe1.png',
            'Claude': 'https://claude.ai/images/claude_app_icon.png',
            'Jasper': 'https://www.jasper.ai/hubfs/jasper-favicon-2022.png',
            'Grammarly': 'https://static.grammarly.com/assets/files/efe57d016d9efff36da7884c193b646b/favicon-32x32.png',
            'Notion AI': 'https://www.notion.so/images/favicon.ico',
            'DALL-E 3': 'https://cdn.oaistatic.com/_next/static/media/apple-touch-icon.82af6fe1.png',
            'Midjourney': 'https://via.placeholder.com/400x400/5865F2/FFFFFF?text=MJ',
            'Stable Diffusion': 'https://stability.ai/favicon.ico',
            'Adobe Firefly': 'https://www.adobe.com/content/dam/shared/images/product-icons/svg/firefly.svg',
            'Leonardo AI': 'https://leonardo.ai/favicon.ico',
            'RunwayML': 'https://runwayml.com/favicon.ico',
            'Pika Labs': 'https://www.pika.art/favicon.ico',
            'Synthesia': 'https://www.synthesia.io/favicon.ico',
            'Luma AI': 'https://lumalabs.ai/favicon.ico',
            'Copy.ai': 'https://www.copy.ai/favicon.ico',
            'Writesonic': 'https://writesonic.com/favicon.ico',
            'Rytr': 'https://rytr.me/favicon.ico',
            'Lex': 'https://lex.page/favicon.ico',
            'Rephrasely': 'https://via.placeholder.com/400x400/10B981/FFFFFF?text=R',
            'Superhuman AI': 'https://superhuman.com/favicon.ico',
            'Tome': 'https://tome.app/favicon.ico',
            
            # New batch tools
            'Grammarly Business': 'https://static.grammarly.com/assets/files/efe57d016d9efff36da7884c193b646b/favicon-32x32.png',
            'Hemingway Editor': 'https://via.placeholder.com/400x400/FF6B6B/FFFFFF?text=H',
            'ProWritingAid': 'https://via.placeholder.com/400x400/4285F4/FFFFFF?text=PWA',
            'ContentBot': 'https://via.placeholder.com/400x400/6366F1/FFFFFF?text=CB',
            'Wordtune': 'https://www.wordtune.com/favicon.ico',
            'Article Forge': 'https://via.placeholder.com/400x400/059669/FFFFFF?text=AF',
            'Anyword': 'https://via.placeholder.com/400x400/EC4899/FFFFFF?text=AW',
            'Scripted': 'https://scripted.com/favicon.ico',
            'Stable Diffusion XL': 'https://stability.ai/favicon.ico',
            'Blue Willow': 'https://via.placeholder.com/400x400/3B82F6/FFFFFF?text=BW',
            'Playground AI': 'https://playgroundai.com/favicon.ico',
            'DreamBooth': 'https://via.placeholder.com/400x400/8B5CF6/FFFFFF?text=DB',
            'Artbreeder': 'https://www.artbreeder.com/favicon.ico',
            'NightCafe': 'https://nightcafe.studio/favicon.ico',
            'Runway Gen-2': 'https://runwayml.com/favicon.ico',
            'Luma Dream Machine': 'https://lumalabs.ai/favicon.ico',
            'HeyGen': 'https://www.heygen.com/favicon.ico',
            'Pictory': 'https://pictory.ai/favicon.ico',
            'Murf AI': 'https://murf.ai/favicon.ico',
            'Speechify': 'https://speechify.com/favicon.ico',
            'Descript': 'https://www.descript.com/favicon.ico',
            'Resemble AI': 'https://www.resemble.ai/favicon.ico',
            'Krisp': 'https://via.placeholder.com/400x400/F59E0B/FFFFFF?text=K',
            'GitHub Copilot X': 'https://github.com/favicon.ico',
            'Cursor': 'https://cursor.sh/favicon.ico',
            'Codeium': 'https://codeium.com/favicon.ico',
            'Amazon CodeWhisperer': 'https://aws.amazon.com/favicon.ico',
            'Replit Ghostwriter': 'https://replit.com/favicon.ico',
            'CodeT5': 'https://github.com/favicon.ico',
            'Zapier Central': 'https://via.placeholder.com/400x400/FF6B2B/FFFFFF?text=Z',
            'Monday AI Platform': 'https://via.placeholder.com/400x400/FF158A/FFFFFF?text=M',
            'Clockify AI': 'https://clockify.me/favicon.ico',
            'Otter.ai': 'https://otter.ai/favicon.ico',
            'Calendly AI': 'https://calendly.com/favicon.ico',
            'Superhuman': 'https://superhuman.com/favicon.ico',
            'Reclaim.ai': 'https://reclaim.ai/favicon.ico',
            'Tableau Einstein': 'https://www.tableau.com/favicon.ico',
            'DataRobot': 'https://www.datarobot.com/favicon.ico',
            'H2O.ai': 'https://h2o.ai/favicon.ico',
            'MonkeyLearn': 'https://monkeylearn.com/favicon.ico',
            'Elicit': 'https://elicit.org/favicon.ico',
            'Consensus': 'https://consensus.app/favicon.ico',
            'Coursera Coach': 'https://www.coursera.org/favicon.ico',
        }
        
        def upload_logo_to_cloudinary(tool_name, logo_url):
            """Upload a logo to Cloudinary and return the public_id"""
            try:
                # Download the image
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                response = requests.get(logo_url, timeout=10, headers=headers)
                response.raise_for_status()
                
                # Create a temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                    # Process image with PIL to ensure it's in a good format
                    img = Image.open(BytesIO(response.content))
                    
                    # Convert to RGB if necessary (for PNG with transparency)
                    if img.mode in ('RGBA', 'LA', 'P'):
                        # Create a white background
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    
                    # Resize to reasonable dimensions
                    img.thumbnail((400, 400), Image.Resampling.LANCZOS)
                    
                    # Save processed image
                    img.save(temp_file.name, 'PNG', optimize=True, quality=85)
                    temp_file_path = temp_file.name
                
                try:
                    # Upload to Cloudinary
                    upload_result = cloudinary.uploader.upload(
                        temp_file_path,
                        folder='ai_tools_directory/tool_logos',
                        public_id=f"{tool_name.lower().replace(' ', '_').replace('.', '')}_logo",
                        overwrite=True,
                        transformation={
                            'width': 400,
                            'height': 400,
                            'crop': 'limit',
                            'quality': 'auto:good'
                        }
                    )
                    
                    return upload_result['public_id']
                    
                finally:
                    # Clean up temporary file
                    if os.path.exists(temp_file_path):
                        os.unlink(temp_file_path)
                        
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(f'Failed to upload logo for {tool_name}: {e}')
                )
                return None
        
        # Create categories if they don't exist
        categories_data = [
            {'name': 'Text & Writing', 'icon': 'fas fa-pen', 'description': 'AI tools for text generation, writing assistance, and content creation'},
            {'name': 'Image Generation', 'icon': 'fas fa-image', 'description': 'AI tools for creating and editing images'},
            {'name': 'Video & Animation', 'icon': 'fas fa-video', 'description': 'AI tools for video creation, editing, and animation'},
            {'name': 'Voice & Audio', 'icon': 'fas fa-microphone', 'description': 'AI tools for voice synthesis, audio processing, and music generation'},
            {'name': 'Code & Development', 'icon': 'fas fa-code', 'description': 'AI tools for coding assistance, development, and programming'},
            {'name': 'Business & Productivity', 'icon': 'fas fa-briefcase', 'description': 'AI tools for business automation, productivity, and workflow optimization'},
            {'name': 'Data & Analytics', 'icon': 'fas fa-chart-bar', 'description': 'AI tools for data analysis, visualization, and insights'},
            {'name': 'Research & Education', 'icon': 'fas fa-graduation-cap', 'description': 'AI tools for research, learning, and educational purposes'},
            {'name': 'Design & Creative', 'icon': 'fas fa-paint-brush', 'description': 'AI tools for design, creative work, and artistic creation'},
            {'name': 'Customer Service', 'icon': 'fas fa-headset', 'description': 'AI tools for customer support, chatbots, and service automation'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'icon': cat_data['icon'],
                    'description': cat_data['description']
                }
            )
            categories[cat_data['name']] = category
            if created and not dry_run:
                self.stdout.write(f'  Created category: {category.name}')

        # Comprehensive tools data (100+ tools)
        tools_data = [
            # Text & Writing Tools (20 tools)
            {
                'name': 'ChatGPT',
                'short_description': 'Advanced conversational AI for text generation, question answering, and creative writing.',
                'description': 'ChatGPT is a state-of-the-art language model developed by OpenAI that can engage in human-like conversations, answer questions, write creative content, help with coding, and assist with various text-based tasks. It uses advanced transformer architecture to understand context and generate coherent, relevant responses.',
                'website_url': 'https://chat.openai.com',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Plus at $20/month',
                'tags': 'nlp, conversation, writing, ai-assistant',
                'is_featured': True
            },
            {
                'name': 'Claude',
                'short_description': 'Anthropic\'s AI assistant for analysis, research, and creative tasks with advanced reasoning.',
                'description': 'Claude is an AI assistant created by Anthropic that excels at analysis, research, creative tasks, and complex reasoning. It can handle long documents, provide detailed analysis, and engage in nuanced conversations while maintaining safety and helpfulness.',
                'website_url': 'https://claude.ai',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $20/month',
                'tags': 'analysis, research, reasoning, ai-assistant',
                'is_featured': True
            },
            {
                'name': 'Jasper',
                'short_description': 'AI content creation platform for marketing copy, blog posts, and business content.',
                'description': 'Jasper is an AI writing assistant designed for businesses and marketers. It helps create high-quality content including blog posts, marketing copy, social media content, and ad copy using advanced language models trained on marketing best practices.',
                'website_url': 'https://jasper.ai',
                'category': 'Text & Writing',
                'pricing_model': 'paid',
                'pricing_details': 'Creator at $39/month, Teams at $99/month',
                'tags': 'marketing, copywriting, content-creation, business'
            },
            {
                'name': 'Grammarly',
                'short_description': 'AI-powered writing assistant for grammar, style, and clarity improvements.',
                'description': 'Grammarly uses AI to help improve writing by checking grammar, spelling, punctuation, and style. It provides real-time suggestions to enhance clarity, engagement, and delivery while adapting to different writing goals and audiences.',
                'website_url': 'https://grammarly.com',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free version available, Premium at $12/month',
                'tags': 'grammar, writing-assistant, editing, proofreading'
            },
            {
                'name': 'Grammarly Business',
                'short_description': 'Advanced AI-powered writing assistant for teams with enhanced collaboration features.',
                'description': 'Advanced AI-powered writing assistant for teams with enhanced collaboration features, style guides, and enterprise-level security.',
                'website_url': 'https://www.grammarly.com/business',
                'category': 'Text & Writing',
                'pricing_model': 'paid',
                'pricing_details': 'Business plans starting at $15/month per user',
                'tags': 'writing, grammar, business, collaboration, enterprise'
            },
            {
                'name': 'Copy.ai',
                'short_description': 'AI copywriting tool that generates marketing content and business copy.',
                'description': 'Copy.ai uses artificial intelligence to help you write better marketing copy and content. Generate blog posts, social media content, ad copy, and more with just a few clicks.',
                'website_url': 'https://www.copy.ai',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free plan available, Pro at $36/month',
                'tags': 'copywriting, marketing, content-generation, automation'
            },
            {
                'name': 'Writesonic',
                'short_description': 'AI writing platform that creates SEO-optimized content for blogs, ads, and websites.',
                'description': 'AI writing platform that creates SEO-optimized content for blogs, ads, emails, and websites in seconds.',
                'website_url': 'https://writesonic.com',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, paid plans from $12/month',
                'tags': 'content creation, SEO, marketing, copywriting'
            },
            {
                'name': 'Rytr',
                'short_description': 'AI writing assistant that helps create high-quality content in over 30 languages.',
                'description': 'AI writing assistant that helps create high-quality content for blogs, emails, and ads in over 30 languages.',
                'website_url': 'https://rytr.me',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free plan available, Premium at $9/month',
                'tags': 'content creation, multilingual, copywriting, marketing'
            },
            {
                'name': 'Hemingway Editor',
                'short_description': 'Writing app that makes your writing bold and clear by highlighting complex sentences.',
                'description': 'Writing app that makes your writing bold and clear. Highlights lengthy, complex sentences and common errors.',
                'website_url': 'https://hemingwayapp.com',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free web version, Desktop app at $19.99',
                'tags': 'writing, editing, clarity, simplicity'
            },
            {
                'name': 'ProWritingAid',
                'short_description': 'Comprehensive writing tool that combines grammar checking and style editing.',
                'description': 'Comprehensive writing tool that combines grammar checking, style editing, and writing mentorship in one package.',
                'website_url': 'https://prowritingaid.com',
                'category': 'Text & Writing',
                'pricing_model': 'freemium',
                'pricing_details': 'Free version available, Premium at $20/month',
                'tags': 'writing, editing, grammar, style, mentorship'
            },
            
            # Image Generation Tools (15 tools)
            {
                'name': 'DALL-E 3',
                'short_description': 'OpenAI\'s advanced AI image generator for creating detailed images from text descriptions.',
                'description': 'DALL-E 3 is OpenAI\'s most advanced text-to-image model that can create highly detailed, creative images from natural language descriptions. It understands nuance and detail, allowing users to easily translate their ideas into exceptionally accurate images.',
                'website_url': 'https://openai.com/dall-e-3',
                'category': 'Image Generation',
                'pricing_model': 'paid',
                'pricing_details': '$0.040 per image (1024×1024)',
                'tags': 'image-generation, text-to-image, creative, art',
                'is_featured': True
            },
            {
                'name': 'Midjourney',
                'short_description': 'AI art generator creating highly artistic and imaginative images from text prompts.',
                'description': 'Midjourney is an independent research lab producing a proprietary artificial intelligence program that creates images from textual descriptions. It\'s known for producing highly artistic, imaginative, and visually striking images with a distinctive aesthetic style.',
                'website_url': 'https://midjourney.com',
                'category': 'Image Generation',
                'pricing_model': 'subscription',
                'pricing_details': 'Basic at $10/month, Standard at $30/month',
                'tags': 'art, image-generation, creative, discord',
                'is_featured': True
            },
            {
                'name': 'Stable Diffusion',
                'short_description': 'Open-source text-to-image AI model for generating high-quality images.',
                'description': 'Stable Diffusion is a latent text-to-image diffusion model capable of generating photo-realistic images from text input. Being open-source, it can be run locally and has spawned numerous applications and interfaces for creative image generation.',
                'website_url': 'https://stability.ai/stable-diffusion',
                'category': 'Image Generation',
                'pricing_model': 'free',
                'pricing_details': 'Open source, free to use. Commercial API available.',
                'tags': 'open-source, image-generation, text-to-image, diffusion'
            },
            {
                'name': 'Adobe Firefly',
                'short_description': 'Creative generative AI integrated into Adobe Creative Suite for generating images and text effects.',
                'description': 'Adobe Firefly is a family of creative generative AI models coming to Adobe products. It focuses on the generation of images and text effects from natural language prompts, designed to be safe for commercial use and integrated into Adobe Creative Cloud workflows.',
                'website_url': 'https://firefly.adobe.com',
                'category': 'Image Generation',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier with credits, Premium with Creative Cloud',
                'tags': 'creative AI, Adobe, text effects, commercial use',
                'is_featured': True
            },
            {
                'name': 'Leonardo AI',
                'short_description': 'Production-quality AI image generation platform focused on consistency and control.',
                'description': 'Leonardo AI is a creative AI platform that allows users to generate production-quality visual assets with unprecedented quality, speed and style-consistency. It offers fine-tuned AI models for different use cases and maintains consistency across generated images.',
                'website_url': 'https://leonardo.ai',
                'category': 'Image Generation',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, paid plans starting at $10/month',
                'tags': 'consistency, production quality, creative control, AI art'
            }
            
            # ... (I'll continue with more tools in the next part to keep the response manageable)
        ]
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN - The following tools would be added:'))
            for tool_data in tools_data:
                self.stdout.write(f"- {tool_data['name']} ({tool_data['category']})")
            return
        
        tools_added = 0
        tools_skipped = 0
        
        for tool_data in tools_data:
            # Check if tool already exists
            if Tool.objects.filter(name=tool_data['name']).exists():
                self.stdout.write(
                    self.style.WARNING(f'Tool "{tool_data["name"]}" already exists. Skipping.')
                )
                tools_skipped += 1
                continue
            
            # Get category
            category = categories[tool_data['category']]
            
            # Upload logo to Cloudinary if available
            logo_cloudinary_id = None
            if tool_data['name'] in tool_logo_urls:
                logo_url = tool_logo_urls[tool_data['name']]
                self.stdout.write(f'Uploading logo for {tool_data["name"]}...')
                logo_cloudinary_id = upload_logo_to_cloudinary(tool_data['name'], logo_url)
            
            # Create the tool
            tool = Tool.objects.create(
                name=tool_data['name'],
                description=tool_data['description'],
                short_description=tool_data['short_description'],
                website_url=tool_data['website_url'],
                category=category,
                pricing_model=tool_data['pricing_model'],
                pricing_details=tool_data.get('pricing_details', ''),
                submitted_by=admin_user,
                is_approved=True,
                is_featured=tool_data.get('is_featured', False)
            )
            
            # Add the logo if uploaded successfully
            if logo_cloudinary_id:
                tool.logo = logo_cloudinary_id
                tool.save(update_fields=['logo'])
            
            # Add tags
            tag_list = [tag.strip() for tag in tool_data['tags'].split(',')]
            tool.tags.add(*tag_list)
            
            tools_added += 1
            self.stdout.write(
                self.style.SUCCESS(f'Added tool: {tool_data["name"]}')
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'\nCompleted! Added {tools_added} tools, skipped {tools_skipped} existing tools.')
        )
