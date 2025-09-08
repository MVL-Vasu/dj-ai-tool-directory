from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tools.models import Tool, Category
from django.utils import timezone
import random
import cloudinary.uploader
import requests
from PIL import Image
from io import BytesIO
import os
import tempfile


class Command(BaseCommand):
    help = 'Add 50 more AI tools to the database'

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
        
        # Logo URLs for the new tools
        tool_logo_urls = {
            'Grammarly Business': 'https://static.grammarly.com/assets/files/efe57d016d9efff36da7884c193b646b/favicon-32x32.png',
            'Hemingway Editor': 'https://hemingwayapp.com/img/apple-touch-icon-152x152.png',
            'ProWritingAid': 'https://prowritingaid.com/Content/images/favicon-96x96.png',
            'Writesonic': 'https://writesonic.com/favicon.ico',
            'Rytr': 'https://rytr.me/favicon.ico',
            'ContentBot': 'https://contentbot.ai/favicon.ico',
            'Wordtune': 'https://www.wordtune.com/favicon.ico',
            'Article Forge': 'https://www.articleforge.com/favicon.ico',
            'Anyword': 'https://anyword.com/favicon.ico',
            'Scripted': 'https://scripted.com/favicon.ico',
            'Adobe Firefly': 'https://www.adobe.com/content/dam/shared/images/product-icons/svg/firefly.svg',
            'Stable Diffusion XL': 'https://stability.ai/favicon.ico',
            'Leonardo AI': 'https://leonardo.ai/favicon.ico',
            'Blue Willow': 'https://www.bluewillow.ai/favicon.ico',
            'Playground AI': 'https://playgroundai.com/favicon.ico',
            'DreamBooth': 'https://via.placeholder.com/400x400/8B5CF6/FFFFFF?text=DB',
            'Artbreeder': 'https://www.artbreeder.com/favicon.ico',
            'NightCafe': 'https://nightcafe.studio/favicon.ico',
            'Runway Gen-2': 'https://runwayml.com/favicon.ico',
            'Pika Labs': 'https://www.pika.art/favicon.ico',
            'Luma Dream Machine': 'https://lumalabs.ai/favicon.ico',
            'Synthesia': 'https://www.synthesia.io/favicon.ico',
            'HeyGen': 'https://www.heygen.com/favicon.ico',
            'Pictory': 'https://pictory.ai/favicon.ico',
            'Murf AI': 'https://murf.ai/favicon.ico',
            'Speechify': 'https://speechify.com/favicon.ico',
            'Descript': 'https://www.descript.com/favicon.ico',
            'Resemble AI': 'https://www.resemble.ai/favicon.ico',
            'Krisp': 'https://krisp.ai/favicon.ico',
            'GitHub Copilot X': 'https://github.com/favicon.ico',
            'Cursor': 'https://cursor.sh/favicon.ico',
            'Codeium': 'https://codeium.com/favicon.ico',
            'Amazon CodeWhisperer': 'https://aws.amazon.com/favicon.ico',
            'Replit Ghostwriter': 'https://replit.com/favicon.ico',
            'CodeT5': 'https://github.com/favicon.ico',
            'Notion AI': 'https://www.notion.so/images/favicon.ico',
            'Zapier Central': 'https://zapier.com/favicon.ico',
            'Monday AI Platform': 'https://monday.com/favicon.ico',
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
                response = requests.get(logo_url, timeout=10, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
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
                        public_id=f"{tool_name.lower().replace(' ', '_').replace('.', '')}_logo_v2",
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
        
        # AI Tools data - Second batch of 50 tools
        tools_data = [
            # Text & Writing (10 tools)
            {
                'name': 'Grammarly Business',
                'description': 'Advanced AI-powered writing assistant for teams with enhanced collaboration features, style guides, and enterprise-level security.',
                'url': 'https://www.grammarly.com/business',
                'category': 'Text & Writing',
                'pricing': 'Paid',
                'tags': 'writing, grammar, business, collaboration, enterprise',
                'is_featured': True
            },
            {
                'name': 'Hemingway Editor',
                'description': 'Writing app that makes your writing bold and clear. Highlights lengthy, complex sentences and common errors.',
                'url': 'https://hemingwayapp.com',
                'category': 'Text & Writing',
                'pricing': 'Freemium',
                'tags': 'writing, editing, clarity, simplicity'
            },
            {
                'name': 'ProWritingAid',
                'description': 'Comprehensive writing tool that combines grammar checking, style editing, and writing mentorship in one package.',
                'url': 'https://prowritingaid.com',
                'category': 'Text & Writing',
                'pricing': 'Freemium',
                'tags': 'writing, editing, grammar, style, mentorship'
            },
            {
                'name': 'Writesonic',
                'description': 'AI writing platform that creates SEO-optimized content for blogs, ads, emails, and websites in seconds.',
                'url': 'https://writesonic.com',
                'category': 'Text & Writing',
                'pricing': 'Freemium',
                'tags': 'content creation, SEO, marketing, copywriting'
            },
            {
                'name': 'Rytr',
                'description': 'AI writing assistant that helps create high-quality content for blogs, emails, and ads in over 30 languages.',
                'url': 'https://rytr.me',
                'category': 'Text & Writing',
                'pricing': 'Freemium',
                'tags': 'content creation, multilingual, copywriting, marketing'
            },
            {
                'name': 'ContentBot',
                'description': 'AI content automation platform that generates blog posts, ad copy, and marketing content at scale.',
                'url': 'https://contentbot.ai',
                'category': 'Text & Writing',
                'pricing': 'Paid',
                'tags': 'automation, content creation, marketing, scaling'
            },
            {
                'name': 'Wordtune',
                'description': 'AI-powered writing companion that understands what you\'re trying to say and suggests ways to make it more clear and compelling.',
                'url': 'https://www.wordtune.com',
                'category': 'Text & Writing',
                'pricing': 'Freemium',
                'tags': 'rewriting, clarity, tone, writing assistant'
            },
            {
                'name': 'Article Forge',
                'description': 'Advanced AI that writes complete, high-quality articles about any topic automatically in just 60 seconds.',
                'url': 'https://www.articleforge.com',
                'category': 'Text & Writing',
                'pricing': 'Paid',
                'tags': 'article generation, automation, SEO, content creation'
            },
            {
                'name': 'Anyword',
                'description': 'AI copywriting platform that predicts which copy will perform best for your audience before you publish.',
                'url': 'https://anyword.com',
                'category': 'Text & Writing',
                'pricing': 'Paid',
                'tags': 'copywriting, performance prediction, marketing, optimization'
            },
            {
                'name': 'Scripted',
                'description': 'AI-powered content platform connecting businesses with freelance writers and automated content generation tools.',
                'url': 'https://scripted.com',
                'category': 'Text & Writing',
                'pricing': 'Paid',
                'tags': 'content creation, freelance, marketplace, automation'
            },

            # Image Generation (8 tools)
            {
                'name': 'Adobe Firefly',
                'description': 'Creative generative AI integrated into Adobe Creative Suite for generating images, text effects, and creative assets.',
                'url': 'https://firefly.adobe.com',
                'category': 'Image Generation',
                'pricing': 'Freemium',
                'tags': 'creative AI, Adobe, text effects, commercial use',
                'is_featured': True
            },
            {
                'name': 'Stable Diffusion XL',
                'description': 'Advanced open-source text-to-image model with improved image quality and composition understanding.',
                'url': 'https://stability.ai/stablediffusion',
                'category': 'Image Generation',
                'pricing': 'Free',
                'tags': 'open source, high quality, text-to-image, AI art'
            },
            {
                'name': 'Leonardo AI',
                'description': 'Production-quality AI image generation platform focused on consistency and controllability for creators.',
                'url': 'https://leonardo.ai',
                'category': 'Image Generation',
                'pricing': 'Freemium',
                'tags': 'consistency, production quality, creative control, AI art'
            },
            {
                'name': 'Blue Willow',
                'description': 'AI image generation tool that creates stunning artwork and photos from simple text prompts.',
                'url': 'https://www.bluewillow.ai',
                'category': 'Image Generation',
                'pricing': 'Free',
                'tags': 'text-to-image, artwork, photos, Discord bot'
            },
            {
                'name': 'Playground AI',
                'description': 'Free AI image generator that creates and edits images online using various AI models and artistic styles.',
                'url': 'https://playgroundai.com',
                'category': 'Image Generation',
                'pricing': 'Freemium',
                'tags': 'image editing, multiple models, artistic styles, online'
            },
            {
                'name': 'DreamBooth',
                'description': 'Fine-tuning technique for Stable Diffusion that allows personalization with just a few images of a subject.',
                'url': 'https://dreambooth.github.io',
                'category': 'Image Generation',
                'pricing': 'Free',
                'tags': 'fine-tuning, personalization, Stable Diffusion, research'
            },
            {
                'name': 'Artbreeder',
                'description': 'Collaborative AI art platform that allows mixing and breeding images to create new artworks.',
                'url': 'https://www.artbreeder.com',
                'category': 'Image Generation',
                'pricing': 'Freemium',
                'tags': 'collaborative, breeding, mixing, portraits, landscapes'
            },
            {
                'name': 'NightCafe',
                'description': 'AI art generator with multiple algorithms and styles for creating unique digital artwork from text descriptions.',
                'url': 'https://nightcafe.studio',
                'category': 'Image Generation',
                'pricing': 'Freemium',
                'tags': 'multiple algorithms, artistic styles, community, competitions'
            },

            # Video & Animation (6 tools)
            {
                'name': 'Runway Gen-2',
                'description': 'Advanced AI video generation tool that creates realistic videos from text descriptions and images.',
                'url': 'https://runwayml.com',
                'category': 'Video & Animation',
                'pricing': 'Paid',
                'tags': 'text-to-video, realistic, advanced AI, content creation',
                'is_featured': True
            },
            {
                'name': 'Pika Labs',
                'description': 'AI video generation platform that creates short videos and animations from text prompts through Discord.',
                'url': 'https://www.pika.art',
                'category': 'Video & Animation',
                'pricing': 'Freemium',
                'tags': 'text-to-video, animations, Discord, short videos'
            },
            {
                'name': 'Luma Dream Machine',
                'description': 'AI model that generates high-quality, realistic videos quickly from text instructions and images.',
                'url': 'https://lumalabs.ai',
                'category': 'Video & Animation',
                'pricing': 'Freemium',
                'tags': 'high quality, realistic, fast generation, text-to-video'
            },
            {
                'name': 'Synthesia',
                'description': 'AI video creation platform that generates professional videos with AI avatars speaking your script.',
                'url': 'https://www.synthesia.io',
                'category': 'Video & Animation',
                'pricing': 'Paid',
                'tags': 'AI avatars, professional videos, multilingual, business'
            },
            {
                'name': 'HeyGen',
                'description': 'AI video generator that creates spokesperson videos with realistic AI avatars and natural voice synthesis.',
                'url': 'https://www.heygen.com',
                'category': 'Video & Animation',
                'pricing': 'Paid',
                'tags': 'spokesperson videos, AI avatars, voice synthesis, marketing'
            },
            {
                'name': 'Pictory',
                'description': 'AI-powered video creation tool that transforms scripts and blog posts into engaging video content automatically.',
                'url': 'https://pictory.ai',
                'category': 'Video & Animation',
                'pricing': 'Paid',
                'tags': 'script to video, blog to video, automatic, content repurposing'
            },

            # Voice & Audio (5 tools)
            {
                'name': 'Murf AI',
                'description': 'AI voice generator with 120+ realistic text-to-speech voices in 20+ languages for various applications.',
                'url': 'https://murf.ai',
                'category': 'Voice & Audio',
                'pricing': 'Freemium',
                'tags': 'text-to-speech, multilingual, realistic voices, commercial use'
            },
            {
                'name': 'Speechify',
                'description': 'AI-powered text-to-speech app that reads any text aloud with natural-sounding voices.',
                'url': 'https://speechify.com',
                'category': 'Voice & Audio',
                'pricing': 'Freemium',
                'tags': 'text-to-speech, reading assistant, accessibility, natural voices'
            },
            {
                'name': 'Descript',
                'description': 'All-in-one audio and video editing platform with AI-powered features like Overdub and Studio Sound.',
                'url': 'https://www.descript.com',
                'category': 'Voice & Audio',
                'pricing': 'Freemium',
                'tags': 'audio editing, video editing, transcription, voice cloning',
                'is_featured': True
            },
            {
                'name': 'Resemble AI',
                'description': 'AI voice cloning platform that creates custom voices for games, audiobooks, and other applications.',
                'url': 'https://www.resemble.ai',
                'category': 'Voice & Audio',
                'pricing': 'Paid',
                'tags': 'voice cloning, custom voices, gaming, audiobooks'
            },
            {
                'name': 'Krisp',
                'description': 'AI-powered noise cancellation app that removes background noise from calls and recordings.',
                'url': 'https://krisp.ai',
                'category': 'Voice & Audio',
                'pricing': 'Freemium',
                'tags': 'noise cancellation, call quality, recording, productivity'
            },

            # Code & Development (6 tools)
            {
                'name': 'GitHub Copilot X',
                'description': 'Advanced AI pair programmer with chat and voice capabilities, pull request support, and command line integration.',
                'url': 'https://github.com/features/copilot',
                'category': 'Code & Development',
                'pricing': 'Paid',
                'tags': 'code completion, pair programming, GitHub integration, advanced AI',
                'is_featured': True
            },
            {
                'name': 'Cursor',
                'description': 'AI-first code editor that integrates advanced AI directly into your coding workflow with natural language editing.',
                'url': 'https://cursor.sh',
                'category': 'Code & Development',
                'pricing': 'Freemium',
                'tags': 'AI editor, natural language, code generation, workflow integration'
            },
            {
                'name': 'Codeium',
                'description': 'Free AI-powered code completion tool that supports 70+ programming languages with enterprise features.',
                'url': 'https://codeium.com',
                'category': 'Code & Development',
                'pricing': 'Freemium',
                'tags': 'code completion, multiple languages, free, enterprise'
            },
            {
                'name': 'Amazon CodeWhisperer',
                'description': 'AI coding companion from AWS that generates code suggestions based on comments and existing code.',
                'url': 'https://aws.amazon.com/codewhisperer',
                'category': 'Code & Development',
                'pricing': 'Freemium',
                'tags': 'AWS, code suggestions, security scanning, enterprise'
            },
            {
                'name': 'Replit Ghostwriter',
                'description': 'AI pair programmer integrated into Replit IDE that helps with code completion, explanation, and generation.',
                'url': 'https://replit.com/site/ghostwriter',
                'category': 'Code & Development',
                'pricing': 'Paid',
                'tags': 'pair programming, IDE integration, code explanation, cloud development'
            },
            {
                'name': 'CodeT5',
                'description': 'Open-source AI model for code understanding and generation tasks including code summarization and translation.',
                'url': 'https://github.com/salesforce/CodeT5',
                'category': 'Code & Development',
                'pricing': 'Free',
                'tags': 'open source, code understanding, summarization, translation'
            },

            # Business & Productivity (8 tools)
            {
                'name': 'Notion AI',
                'description': 'AI assistant built into Notion that helps with writing, brainstorming, editing, and summarizing content.',
                'url': 'https://www.notion.so/product/ai',
                'category': 'Business & Productivity',
                'pricing': 'Paid',
                'tags': 'workspace, writing assistant, brainstorming, content creation',
                'is_featured': True
            },
            {
                'name': 'Zapier Central',
                'description': 'AI-powered automation platform that creates workflows and automates tasks across thousands of apps.',
                'url': 'https://zapier.com/central',
                'category': 'Business & Productivity',
                'pricing': 'Paid',
                'tags': 'automation, workflow, integration, productivity'
            },
            {
                'name': 'Monday AI Platform',
                'description': 'Project management platform enhanced with AI for task automation, insights, and workflow optimization.',
                'url': 'https://monday.com',
                'category': 'Business & Productivity',
                'pricing': 'Paid',
                'tags': 'project management, task automation, insights, team collaboration'
            },
            {
                'name': 'Clockify AI',
                'description': 'Time tracking software with AI-powered features for automatic time detection and productivity insights.',
                'url': 'https://clockify.me',
                'category': 'Business & Productivity',
                'pricing': 'Freemium',
                'tags': 'time tracking, automatic detection, productivity, insights'
            },
            {
                'name': 'Otter.ai',
                'description': 'AI meeting assistant that records, transcribes, and summarizes meetings with actionable insights.',
                'url': 'https://otter.ai',
                'category': 'Business & Productivity',
                'pricing': 'Freemium',
                'tags': 'meeting transcription, AI assistant, summaries, collaboration'
            },
            {
                'name': 'Calendly AI',
                'description': 'Smart scheduling platform that uses AI to optimize meeting times and reduce scheduling conflicts.',
                'url': 'https://calendly.com',
                'category': 'Business & Productivity',
                'pricing': 'Freemium',
                'tags': 'scheduling, calendar optimization, meeting coordination, productivity'
            },
            {
                'name': 'Superhuman',
                'description': 'AI-powered email client that helps achieve inbox zero with intelligent features and shortcuts.',
                'url': 'https://superhuman.com',
                'category': 'Business & Productivity',
                'pricing': 'Paid',
                'tags': 'email management, inbox zero, productivity, AI assistance'
            },
            {
                'name': 'Reclaim.ai',
                'description': 'AI calendar assistant that automatically schedules tasks, habits, and breaks to optimize productivity.',
                'url': 'https://reclaim.ai',
                'category': 'Business & Productivity',
                'pricing': 'Freemium',
                'tags': 'calendar management, automatic scheduling, productivity optimization, habits'
            },

            # Data & Analytics (4 tools)
            {
                'name': 'Tableau Einstein',
                'description': 'AI-powered analytics platform that provides automated insights and natural language queries for data visualization.',
                'url': 'https://www.tableau.com/products/einstein',
                'category': 'Data & Analytics',
                'pricing': 'Paid',
                'tags': 'data visualization, automated insights, natural language queries, enterprise',
                'is_featured': True
            },
            {
                'name': 'DataRobot',
                'description': 'Enterprise AI platform that automates machine learning model development and deployment at scale.',
                'url': 'https://www.datarobot.com',
                'category': 'Data & Analytics',
                'pricing': 'Paid',
                'tags': 'machine learning, model automation, enterprise, deployment'
            },
            {
                'name': 'H2O.ai',
                'description': 'Open-source machine learning platform with automated machine learning capabilities for data scientists.',
                'url': 'https://h2o.ai',
                'category': 'Data & Analytics',
                'pricing': 'Freemium',
                'tags': 'machine learning, open source, automated ML, data science'
            },
            {
                'name': 'MonkeyLearn',
                'description': 'No-code text analysis platform that uses AI to extract insights from customer feedback and surveys.',
                'url': 'https://monkeylearn.com',
                'category': 'Data & Analytics',
                'pricing': 'Freemium',
                'tags': 'text analysis, no-code, customer feedback, sentiment analysis'
            },

            # Research & Education (3 tools)
            {
                'name': 'Elicit',
                'description': 'AI research assistant that helps find, summarize, and extract data from academic papers and research.',
                'url': 'https://elicit.org',
                'category': 'Research & Education',
                'pricing': 'Freemium',
                'tags': 'academic research, paper analysis, data extraction, literature review'
            },
            {
                'name': 'Consensus',
                'description': 'AI-powered search engine that finds and summarizes scientific research to answer questions with evidence.',
                'url': 'https://consensus.app',
                'category': 'Research & Education',
                'pricing': 'Freemium',
                'tags': 'scientific research, evidence-based, search engine, academic'
            },
            {
                'name': 'Coursera Coach',
                'description': 'AI-powered learning assistant that provides personalized study plans and answers questions about course content.',
                'url': 'https://www.coursera.org',
                'category': 'Research & Education',
                'pricing': 'Freemium',
                'tags': 'personalized learning, study plans, course assistance, education'
            }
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
            
            # Get or create category
            category, created = Category.objects.get_or_create(
                name=tool_data['category'],
                defaults={'description': f'Tools for {tool_data["category"].lower()}'}
            )
            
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
                short_description=tool_data['description'][:300],  # Use first 300 chars as short description
                website_url=tool_data['url'],
                category=category,
                pricing_model=tool_data['pricing'].lower(),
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
