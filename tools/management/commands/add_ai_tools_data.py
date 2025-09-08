from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tools.models import Tool, Category
from django.utils.text import slugify
import random


class Command(BaseCommand):
    help = 'Add 50 top and latest AI tools to the database'

    def handle(self, *args, **options):
        self.stdout.write('Adding 50 AI tools to the database...')
        
        # Get or create admin user as submitter
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_staff': True,
                'is_superuser': True
            }
        )
        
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
                    'slug': slugify(cat_data['name']),
                    'icon': cat_data['icon'],
                    'description': cat_data['description']
                }
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(f'  Created category: {category.name}')

        # Define 50 top and latest AI tools
        tools_data = [
            # Text & Writing Tools
            {
                'name': 'ChatGPT',
                'category': 'Text & Writing',
                'short_description': 'Advanced conversational AI for text generation, question answering, and creative writing.',
                'description': 'ChatGPT is a state-of-the-art language model developed by OpenAI that can engage in human-like conversations, answer questions, write creative content, help with coding, and assist with various text-based tasks. It uses advanced transformer architecture to understand context and generate coherent, relevant responses.',
                'website_url': 'https://chat.openai.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Plus at $20/month',
                'tags': ['nlp', 'conversation', 'writing', 'ai-assistant']
            },
            {
                'name': 'Claude',
                'category': 'Text & Writing',
                'short_description': 'Anthropic\'s AI assistant for analysis, research, and creative tasks with advanced reasoning.',
                'description': 'Claude is an AI assistant created by Anthropic that excels at analysis, research, creative tasks, and complex reasoning. It can handle long documents, provide detailed analysis, and engage in nuanced conversations while maintaining safety and helpfulness.',
                'website_url': 'https://claude.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $20/month',
                'tags': ['analysis', 'research', 'reasoning', 'ai-assistant']
            },
            {
                'name': 'Jasper',
                'category': 'Text & Writing',
                'short_description': 'AI content creation platform for marketing copy, blog posts, and business content.',
                'description': 'Jasper is an AI writing assistant designed for businesses and marketers. It helps create high-quality content including blog posts, marketing copy, social media content, and ad copy using advanced language models trained on marketing best practices.',
                'website_url': 'https://jasper.ai',
                'pricing_model': 'paid',
                'pricing_details': 'Creator at $39/month, Teams at $99/month',
                'tags': ['marketing', 'copywriting', 'content-creation', 'business']
            },
            {
                'name': 'Grammarly',
                'category': 'Text & Writing',
                'short_description': 'AI-powered writing assistant for grammar, style, and clarity improvements.',
                'description': 'Grammarly uses AI to help improve writing by checking grammar, spelling, punctuation, and style. It provides real-time suggestions to enhance clarity, engagement, and delivery while adapting to different writing goals and audiences.',
                'website_url': 'https://grammarly.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free version available, Premium at $12/month',
                'tags': ['grammar', 'writing-assistant', 'editing', 'proofreading']
            },
            {
                'name': 'Notion AI',
                'category': 'Text & Writing',
                'short_description': 'AI writing assistant integrated into Notion for enhanced productivity and content creation.',
                'description': 'Notion AI brings powerful AI capabilities directly into your Notion workspace, helping you write better, think bigger, and augment creativity. It can help with brainstorming, writing, editing, summarizing, and translating content within your notes and documents.',
                'website_url': 'https://notion.so/product/ai',
                'pricing_model': 'paid',
                'pricing_details': '$10/month per member add-on',
                'tags': ['productivity', 'note-taking', 'writing', 'workspace']
            },
            
            # Image Generation Tools
            {
                'name': 'DALL-E 3',
                'category': 'Image Generation',
                'short_description': 'OpenAI\'s advanced AI image generator for creating detailed images from text descriptions.',
                'description': 'DALL-E 3 is OpenAI\'s most advanced text-to-image model that can create highly detailed, creative images from natural language descriptions. It understands nuance and detail, allowing users to easily translate their ideas into exceptionally accurate images.',
                'website_url': 'https://openai.com/dall-e-3',
                'pricing_model': 'paid',
                'pricing_details': '$0.040 per image (1024×1024), $0.080 per image (1792×1024 or 1024×1792)',
                'tags': ['image-generation', 'text-to-image', 'creative', 'art']
            },
            {
                'name': 'Midjourney',
                'category': 'Image Generation',
                'short_description': 'AI art generator creating highly artistic and imaginative images from text prompts.',
                'description': 'Midjourney is an independent research lab producing a proprietary artificial intelligence program that creates images from textual descriptions. It\'s known for producing highly artistic, imaginative, and visually striking images with a distinctive aesthetic style.',
                'website_url': 'https://midjourney.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Basic at $10/month, Standard at $30/month, Pro at $60/month',
                'tags': ['art', 'image-generation', 'creative', 'discord']
            },
            {
                'name': 'Stable Diffusion',
                'category': 'Image Generation',
                'short_description': 'Open-source text-to-image AI model for generating high-quality images.',
                'description': 'Stable Diffusion is a latent text-to-image diffusion model capable of generating photo-realistic images from text input. Being open-source, it can be run locally and has spawned numerous applications and interfaces for creative image generation.',
                'website_url': 'https://stability.ai/stable-diffusion',
                'pricing_model': 'free',
                'pricing_details': 'Open source, free to use. Commercial API available.',
                'tags': ['open-source', 'image-generation', 'text-to-image', 'diffusion']
            },
            {
                'name': 'Adobe Firefly',
                'category': 'Image Generation',
                'short_description': 'Adobe\'s AI image generator integrated with Creative Cloud applications.',
                'description': 'Adobe Firefly is a family of creative generative AI models coming to Adobe products. It focuses on the generation of images and text effects from natural language prompts, designed to be safe for commercial use and integrated into Adobe Creative Cloud workflows.',
                'website_url': 'https://firefly.adobe.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier with credits, Premium with Creative Cloud subscription',
                'tags': ['adobe', 'creative-cloud', 'image-generation', 'commercial']
            },
            {
                'name': 'Leonardo AI',
                'category': 'Image Generation',
                'short_description': 'AI image generator focused on consistency and control for creative projects.',
                'description': 'Leonardo AI is a creative AI platform that allows users to generate production-quality visual assets with unprecedented quality, speed and style-consistency. It offers fine-tuned AI models for different use cases and maintains consistency across generated images.',
                'website_url': 'https://leonardo.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, paid plans starting at $10/month',
                'tags': ['consistency', 'creative', 'production', 'style-control']
            },
            
            # Video & Animation Tools
            {
                'name': 'RunwayML',
                'category': 'Video & Animation',
                'short_description': 'AI video generation and editing platform for creative professionals.',
                'description': 'Runway is an applied AI research company shaping the next era of art, entertainment and human creativity. Their platform offers AI-powered video generation, editing, and enhancement tools including text-to-video, image-to-video, and advanced video editing capabilities.',
                'website_url': 'https://runwayml.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $15/month, Team at $35/month',
                'tags': ['video-generation', 'video-editing', 'creative', 'ai-video']
            },
            {
                'name': 'Pika Labs',
                'category': 'Video & Animation',
                'short_description': 'AI video generator creating short videos from text and image prompts.',
                'description': 'Pika Labs is an AI video generation platform that creates engaging short videos from simple text prompts or images. It focuses on making video creation accessible to everyone, allowing users to generate professional-looking videos without traditional video production skills.',
                'website_url': 'https://pika.art',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, paid plans for extended usage',
                'tags': ['video-generation', 'text-to-video', 'short-video', 'accessible']
            },
            {
                'name': 'Synthesia',
                'category': 'Video & Animation',
                'short_description': 'AI video platform creating professional videos with AI avatars and voices.',
                'description': 'Synthesia is an AI video generation platform that allows you to create professional videos with AI avatars and voiceovers in multiple languages. It\'s designed for corporate training, marketing, and educational content creation without the need for cameras or studios.',
                'website_url': 'https://synthesia.io',
                'pricing_model': 'subscription',
                'pricing_details': 'Starter at $30/month, Creator at $90/month, Enterprise custom',
                'tags': ['ai-avatars', 'corporate-video', 'training', 'multilingual']
            },
            {
                'name': 'Luma AI',
                'category': 'Video & Animation',
                'short_description': '3D capture and AI-powered visual effects for immersive content creation.',
                'description': 'Luma AI specializes in 3D capture technology and AI-powered visual effects. It allows users to capture real-world objects and scenes in 3D using just a smartphone, and provides tools for creating immersive, photorealistic 3D content and visual effects.',
                'website_url': 'https://lumalabs.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier for personal use, Pro plans for commercial use',
                'tags': ['3d-capture', 'visual-effects', 'photorealistic', 'mobile']
            },
            
            # Voice & Audio Tools
            {
                'name': 'ElevenLabs',
                'category': 'Voice & Audio',
                'short_description': 'Advanced AI voice synthesis for realistic speech generation and voice cloning.',
                'description': 'ElevenLabs provides cutting-edge AI voice synthesis technology that can generate incredibly realistic speech in multiple languages and voices. It offers voice cloning capabilities, allowing users to create custom voices or replicate existing ones with high fidelity.',
                'website_url': 'https://elevenlabs.io',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Creator at $5/month, Pro at $22/month',
                'tags': ['voice-synthesis', 'voice-cloning', 'text-to-speech', 'multilingual']
            },
            {
                'name': 'Murf AI',
                'category': 'Voice & Audio',
                'short_description': 'AI voice generator for creating professional voiceovers and speech synthesis.',
                'description': 'Murf AI is a comprehensive AI voice generation platform that enables users to create professional-quality voiceovers for videos, presentations, and other content. It offers a wide range of natural-sounding voices across different languages, ages, and accents.',
                'website_url': 'https://murf.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Basic at $13/month, Pro at $26/month',
                'tags': ['voiceover', 'professional', 'multilingual', 'presentation']
            },
            {
                'name': 'Descript',
                'category': 'Voice & Audio',
                'short_description': 'AI-powered audio and video editing with text-based editing and voice synthesis.',
                'description': 'Descript is a collaborative audio and video editing platform that uses AI to enable text-based editing. Users can edit audio and video by editing text transcripts, and it includes AI voice synthesis features for creating overdubs and corrections.',
                'website_url': 'https://descript.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Creator at $12/month, Pro at $24/month',
                'tags': ['audio-editing', 'video-editing', 'transcription', 'overdub']
            },
            {
                'name': 'AIVA',
                'category': 'Voice & Audio',
                'short_description': 'AI music composer creating original soundtracks and musical compositions.',
                'description': 'AIVA (Artificial Intelligence Virtual Artist) is an AI music composition platform that creates original musical pieces in various styles and genres. It\'s designed for content creators, game developers, and filmmakers who need custom music for their projects.',
                'website_url': 'https://aiva.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Standard at €11/month, Pro at €33/month',
                'tags': ['music-composition', 'soundtrack', 'original-music', 'content-creation']
            },
            
            # Code & Development Tools
            {
                'name': 'GitHub Copilot',
                'category': 'Code & Development',
                'short_description': 'AI pair programmer providing code suggestions and completions in real-time.',
                'description': 'GitHub Copilot is an AI pair programmer that provides intelligent code completions and suggestions as you type. Powered by OpenAI Codex, it understands context from comments and code to suggest entire lines or functions, supporting dozens of programming languages.',
                'website_url': 'https://github.com/features/copilot',
                'pricing_model': 'subscription',
                'pricing_details': 'Individual at $10/month, Business at $19/month per user',
                'tags': ['code-completion', 'pair-programming', 'github', 'productivity']
            },
            {
                'name': 'Cursor',
                'category': 'Code & Development',
                'short_description': 'AI-powered code editor built for pair-programming with AI.',
                'description': 'Cursor is a code editor built from the ground up for AI pair programming. It provides powerful AI features including code generation, editing, and debugging assistance, designed to work seamlessly with your development workflow.',
                'website_url': 'https://cursor.sh',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $20/month',
                'tags': ['code-editor', 'ai-programming', 'development', 'productivity']
            },
            {
                'name': 'Codeium',
                'category': 'Code & Development',
                'short_description': 'Free AI code acceleration toolkit with intelligent autocomplete and chat.',
                'description': 'Codeium is a free AI-powered toolkit for developers that provides intelligent code autocomplete, chat assistance, and code generation. It supports over 70 programming languages and integrates with popular IDEs to accelerate development workflows.',
                'website_url': 'https://codeium.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free for individuals, Teams at $12/month per user',
                'tags': ['free', 'autocomplete', 'multi-language', 'ide-integration']
            },
            {
                'name': 'Replit Ghostwriter',
                'category': 'Code & Development',
                'short_description': 'AI programming assistant integrated into the Replit online IDE.',
                'description': 'Replit Ghostwriter is an AI programming assistant that helps you write code faster and with fewer errors. Integrated directly into the Replit online IDE, it provides code suggestions, completions, and explanations to enhance your coding experience.',
                'website_url': 'https://replit.com/ghostwriter',
                'pricing_model': 'subscription',
                'pricing_details': 'Part of Replit Core at $7/month',
                'tags': ['online-ide', 'code-assistance', 'learning', 'collaboration']
            },
            
            # Business & Productivity Tools
            {
                'name': 'Monday.com AI',
                'category': 'Business & Productivity',
                'short_description': 'AI-powered project management and workflow automation platform.',
                'description': 'Monday.com incorporates AI to enhance project management and team collaboration. It provides intelligent automation, predictive analytics, and smart recommendations to help teams work more efficiently and make data-driven decisions.',
                'website_url': 'https://monday.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Basic at $8/month, Standard at $10/month, Pro at $16/month per user',
                'tags': ['project-management', 'automation', 'collaboration', 'analytics']
            },
            {
                'name': 'Otter.ai',
                'category': 'Business & Productivity',
                'short_description': 'AI meeting assistant providing real-time transcription and meeting summaries.',
                'description': 'Otter.ai uses AI to provide real-time transcription of meetings, interviews, and conversations. It can identify speakers, generate meeting summaries, and extract action items, making it easier to capture and share important information from verbal discussions.',
                'website_url': 'https://otter.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $10/month, Business at $20/month per user',
                'tags': ['transcription', 'meetings', 'note-taking', 'collaboration']
            },
            {
                'name': 'Calendly AI',
                'category': 'Business & Productivity',
                'short_description': 'Intelligent scheduling platform with AI-powered meeting optimization.',
                'description': 'Calendly uses AI to optimize meeting scheduling by analyzing availability patterns, suggesting optimal meeting times, and automating scheduling workflows. It integrates with calendar systems to provide seamless scheduling experiences.',
                'website_url': 'https://calendly.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Essentials at $8/month, Professional at $12/month',
                'tags': ['scheduling', 'calendar', 'automation', 'productivity']
            },
            {
                'name': 'Zapier',
                'category': 'Business & Productivity',
                'short_description': 'Automation platform connecting apps and services with AI-powered workflows.',
                'description': 'Zapier is an automation platform that connects your apps and services together. With AI enhancements, it can create intelligent workflows, automate repetitive tasks, and help businesses operate more efficiently by connecting over 5,000 different applications.',
                'website_url': 'https://zapier.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Starter at $19.99/month, Professional at $49/month',
                'tags': ['automation', 'integration', 'workflow', 'productivity']
            },
            
            # Data & Analytics Tools
            {
                'name': 'DataRobot',
                'category': 'Data & Analytics',
                'short_description': 'Enterprise AI platform for automated machine learning and predictive analytics.',
                'description': 'DataRobot is an enterprise AI platform that democratizes data science by automating the machine learning workflow. It enables organizations to build and deploy predictive models quickly, providing automated feature engineering, model selection, and deployment.',
                'website_url': 'https://datarobot.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Enterprise pricing, contact for quotes',
                'tags': ['automl', 'enterprise', 'predictive-analytics', 'machine-learning']
            },
            {
                'name': 'H2O.ai',
                'category': 'Data & Analytics',
                'short_description': 'Open-source machine learning platform for data scientists and developers.',
                'description': 'H2O.ai provides open-source machine learning and AI platforms that make it easier for data scientists and developers to build and deploy intelligent applications. It offers automated machine learning, model interpretability, and scalable ML platforms.',
                'website_url': 'https://h2o.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Open source version free, Enterprise edition with custom pricing',
                'tags': ['open-source', 'machine-learning', 'automl', 'scalable']
            },
            {
                'name': 'Tableau Pulse',
                'category': 'Data & Analytics',
                'short_description': 'AI-powered data visualization and business intelligence platform.',
                'description': 'Tableau Pulse uses AI to provide intelligent data insights and automated analytics. It helps users discover patterns, anomalies, and trends in their data through natural language queries and smart visualizations.',
                'website_url': 'https://tableau.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Creator at $70/month, Explorer at $35/month, Viewer at $15/month',
                'tags': ['data-visualization', 'business-intelligence', 'analytics', 'insights']
            },
            {
                'name': 'Databricks',
                'category': 'Data & Analytics',
                'short_description': 'Unified analytics platform for big data and machine learning.',
                'description': 'Databricks provides a unified analytics platform that combines data engineering, data science, and machine learning. It offers collaborative notebooks, automated cluster management, and integrated ML workflows for processing large-scale data.',
                'website_url': 'https://databricks.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Usage-based pricing, contact for specific quotes',
                'tags': ['big-data', 'machine-learning', 'collaborative', 'unified-platform']
            },
            
            # Research & Education Tools
            {
                'name': 'Semantic Scholar',
                'category': 'Research & Education',
                'short_description': 'AI-powered academic search engine for scientific literature discovery.',
                'description': 'Semantic Scholar is a free, AI-powered research tool for scientific literature. It uses AI to help scholars discover relevant research, understand paper relationships, and track research trends across millions of academic papers.',
                'website_url': 'https://semanticscholar.org',
                'pricing_model': 'free',
                'pricing_details': 'Completely free for academic and research use',
                'tags': ['academic-search', 'research', 'literature-review', 'scientific']
            },
            {
                'name': 'Consensus',
                'category': 'Research & Education',
                'short_description': 'AI-powered search engine for finding scientific research insights.',
                'description': 'Consensus is an AI-powered search engine that finds insights from scientific research. It extracts key findings from academic papers and presents evidence-based answers to research questions, helping researchers and students access scientific knowledge more efficiently.',
                'website_url': 'https://consensus.app',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium at $6.99/month, Pro at $11.99/month',
                'tags': ['research', 'scientific', 'evidence-based', 'insights']
            },
            {
                'name': 'Elicit',
                'category': 'Research & Education',
                'short_description': 'AI research assistant for literature reviews and research automation.',
                'description': 'Elicit is an AI research assistant that helps automate parts of the research workflow. It can find relevant papers, extract key information, brainstorm ideas, and help with literature reviews using language models trained on academic content.',
                'website_url': 'https://elicit.org',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Plus at $10/month, Pro at $25/month',
                'tags': ['literature-review', 'research-automation', 'academic', 'workflow']
            },
            {
                'name': 'Scholarcy',
                'category': 'Research & Education',
                'short_description': 'AI article summarizer for research papers and academic literature.',
                'description': 'Scholarcy is an AI-powered article summarization tool designed for researchers and students. It can quickly summarize research papers, extract key information, and create structured summaries that highlight the main findings and methodologies.',
                'website_url': 'https://scholarcy.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium at $7.99/month',
                'tags': ['summarization', 'academic', 'research-papers', 'extraction']
            },
            
            # Design & Creative Tools
            {
                'name': 'Canva AI',
                'category': 'Design & Creative',
                'short_description': 'AI-powered design platform for creating graphics, presentations, and visual content.',
                'description': 'Canva incorporates AI to enhance the design process with features like Magic Design, Background Remover, and AI-powered design suggestions. It makes professional design accessible to everyone through intelligent templates and automated design assistance.',
                'website_url': 'https://canva.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $12.95/month, Teams at $14.99/month per user',
                'tags': ['graphic-design', 'templates', 'presentations', 'accessible']
            },
            {
                'name': 'Figma AI',
                'category': 'Design & Creative',
                'short_description': 'Collaborative design tool enhanced with AI for UI/UX design and prototyping.',
                'description': 'Figma uses AI to enhance collaborative design workflows with features like auto-layout improvements, design system suggestions, and intelligent component recommendations. It\'s widely used for UI/UX design, prototyping, and design collaboration.',
                'website_url': 'https://figma.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Professional at $12/month, Organization at $45/month per user',
                'tags': ['ui-ux', 'collaboration', 'prototyping', 'design-systems']
            },
            {
                'name': 'Looka',
                'category': 'Design & Creative',
                'short_description': 'AI logo maker and brand identity designer for businesses.',
                'description': 'Looka uses AI to help businesses create professional logos and brand identities. By analyzing design preferences and industry trends, it generates custom logo options and provides complete brand kits including business cards, social media assets, and more.',
                'website_url': 'https://looka.com',
                'pricing_model': 'paid',
                'pricing_details': 'Basic logo $20, Premium logo $65, Brand Kit $96',
                'tags': ['logo-design', 'branding', 'business', 'identity']
            },
            {
                'name': 'Remove.bg',
                'category': 'Design & Creative',
                'short_description': 'AI-powered background removal tool for images.',
                'description': 'Remove.bg uses advanced AI to automatically remove backgrounds from images with high precision. It\'s particularly effective for people, products, animals, and cars, making it a popular tool for e-commerce, marketing, and creative projects.',
                'website_url': 'https://remove.bg',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Subscription at $9/month, API pricing available',
                'tags': ['background-removal', 'image-editing', 'e-commerce', 'automation']
            },
            
            # Customer Service Tools
            {
                'name': 'Intercom',
                'category': 'Customer Service',
                'short_description': 'AI-powered customer service platform with chatbots and support automation.',
                'description': 'Intercom provides AI-powered customer service solutions including intelligent chatbots, automated routing, and conversation summarization. It helps businesses provide better customer support through automation while maintaining personal connections.',
                'website_url': 'https://intercom.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Essential at $74/month, Advanced at $395/month, Expert at $785/month',
                'tags': ['customer-support', 'chatbots', 'automation', 'conversations']
            },
            {
                'name': 'Zendesk AI',
                'category': 'Customer Service',
                'short_description': 'AI-enhanced customer service and support ticket management platform.',
                'description': 'Zendesk incorporates AI to enhance customer service operations with intelligent ticket routing, automated responses, sentiment analysis, and predictive support insights. It helps organizations provide more efficient and effective customer support.',
                'website_url': 'https://zendesk.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Suite Team at $49/month, Suite Growth at $79/month, Suite Professional at $99/month per agent',
                'tags': ['ticket-management', 'customer-support', 'sentiment-analysis', 'routing']
            },
            {
                'name': 'LiveChat AI',
                'category': 'Customer Service',
                'short_description': 'AI-powered live chat software with automated customer interactions.',
                'description': 'LiveChat provides AI-enhanced live chat solutions that can automatically handle customer inquiries, provide instant responses, and escalate complex issues to human agents. It improves response times and customer satisfaction.',
                'website_url': 'https://livechat.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Starter at $20/month, Team at $41/month, Business at $59/month per agent',
                'tags': ['live-chat', 'automation', 'customer-interaction', 'escalation']
            },
            {
                'name': 'Freshworks AI',
                'category': 'Customer Service',
                'short_description': 'AI-powered customer experience platform with intelligent automation.',
                'description': 'Freshworks uses AI to provide intelligent customer experience solutions including predictive contact scoring, automated workflow suggestions, and intelligent ticket routing. It helps businesses deliver personalized customer experiences at scale.',
                'website_url': 'https://freshworks.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Growth at $15/month, Pro at $49/month, Enterprise at $79/month per agent',
                'tags': ['customer-experience', 'predictive', 'workflow-automation', 'personalization']
            },
            
            # Additional Popular Tools
            {
                'name': 'Perplexity AI',
                'category': 'Research & Education',
                'short_description': 'AI-powered search engine providing accurate answers with source citations.',
                'description': 'Perplexity AI is an AI-powered search engine that provides direct answers to questions with proper source citations. It combines the power of large language models with real-time web search to deliver accurate, up-to-date information.',
                'website_url': 'https://perplexity.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $20/month',
                'tags': ['search-engine', 'question-answering', 'citations', 'real-time']
            },
            {
                'name': 'Replika',
                'category': 'Text & Writing',
                'short_description': 'AI companion chatbot for personal conversations and emotional support.',
                'description': 'Replika is an AI companion designed to be a personal chatbot that learns from conversations to become more like the user. It provides emotional support, companionship, and engaging conversations using advanced natural language processing.',
                'website_url': 'https://replika.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free version available, Pro at $7.99/month',
                'tags': ['companion', 'emotional-support', 'personal', 'conversational']
            },
            {
                'name': 'Character.AI',
                'category': 'Text & Writing',
                'short_description': 'Platform for creating and interacting with AI characters and personalities.',
                'description': 'Character.AI allows users to create and chat with AI characters that have distinct personalities, backgrounds, and speaking styles. It\'s used for creative writing, roleplay, language learning, and entertainment through AI-powered character interactions.',
                'website_url': 'https://character.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Plus at $9.99/month',
                'tags': ['character-creation', 'roleplay', 'entertainment', 'personalities']
            },
            {
                'name': 'Anthropic Claude 3',
                'category': 'Text & Writing',
                'short_description': 'Latest version of Claude AI with enhanced reasoning and analysis capabilities.',
                'description': 'Claude 3 represents Anthropic\'s most advanced AI assistant, offering superior reasoning, analysis, and creative capabilities. It excels at complex tasks requiring deep understanding, nuanced responses, and ethical considerations.',
                'website_url': 'https://claude.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $20/month',
                'tags': ['advanced-reasoning', 'analysis', 'ethics', 'complex-tasks']
            },
            {
                'name': 'Gemini Pro',
                'category': 'Text & Writing',
                'short_description': 'Google\'s advanced AI model for text, code, and multimodal tasks.',
                'description': 'Gemini Pro is Google\'s most capable AI model that can understand and generate text, code, images, and audio. It offers advanced reasoning capabilities and can handle complex, multi-step problems across various domains.',
                'website_url': 'https://gemini.google.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Advanced features in Google One AI Premium',
                'tags': ['multimodal', 'google', 'reasoning', 'code-generation']
            },
            {
                'name': 'Hugging Face',
                'category': 'Code & Development',
                'short_description': 'Open-source platform for machine learning models and AI development.',
                'description': 'Hugging Face is the leading open-source platform for machine learning, providing access to thousands of pre-trained models, datasets, and tools. It democratizes AI by making state-of-the-art models accessible to developers and researchers worldwide.',
                'website_url': 'https://huggingface.co',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $9/month, Enterprise custom pricing',
                'tags': ['open-source', 'machine-learning', 'models', 'community']
            },
            {
                'name': 'LangChain',
                'category': 'Code & Development',
                'short_description': 'Framework for developing applications with large language models.',
                'description': 'LangChain is a framework designed to help developers build applications with large language models. It provides tools for creating chains of reasoning, memory systems, and integrations with external data sources and APIs.',
                'website_url': 'https://langchain.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Open source framework, LangSmith platform has usage-based pricing',
                'tags': ['framework', 'llm-development', 'chains', 'integration']
            },
            {
                'name': 'Weights & Biases',
                'category': 'Data & Analytics',
                'short_description': 'MLOps platform for experiment tracking and model management.',
                'description': 'Weights & Biases (W&B) is an MLOps platform that helps data scientists and ML engineers track experiments, visualize model performance, and manage the machine learning lifecycle from experimentation to production.',
                'website_url': 'https://wandb.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free for personal use, Team at $50/month per user, Enterprise custom',
                'tags': ['mlops', 'experiment-tracking', 'model-management', 'visualization']
            }
        ]

        # Add tools to database
        added_count = 0
        updated_count = 0
        
        for tool_data in tools_data:
            try:
                category = categories[tool_data['category']]
                
                # Check if tool already exists
                existing_tool = Tool.objects.filter(name=tool_data['name']).first()
                
                if existing_tool:
                    # Update existing tool
                    existing_tool.category = category
                    existing_tool.short_description = tool_data['short_description']
                    existing_tool.description = tool_data['description']
                    existing_tool.website_url = tool_data['website_url']
                    existing_tool.pricing_model = tool_data['pricing_model']
                    existing_tool.pricing_details = tool_data['pricing_details']
                    existing_tool.is_approved = True
                    existing_tool.save()
                    
                    # Update tags
                    existing_tool.tags.clear()
                    for tag in tool_data['tags']:
                        existing_tool.tags.add(tag)
                    
                    updated_count += 1
                    self.stdout.write(f'  Updated: {existing_tool.name}')
                else:
                    # Create new tool
                    tool = Tool.objects.create(
                        name=tool_data['name'],
                        slug=slugify(tool_data['name']),
                        category=category,
                        short_description=tool_data['short_description'],
                        description=tool_data['description'],
                        website_url=tool_data['website_url'],
                        pricing_model=tool_data['pricing_model'],
                        pricing_details=tool_data['pricing_details'],
                        submitted_by=admin_user,
                        is_approved=True,
                        is_featured=random.choice([True, False]),  # Randomly feature some tools
                        views_count=random.randint(50, 1000)  # Add some realistic view counts
                    )
                    
                    # Add tags
                    for tag in tool_data['tags']:
                        tool.tags.add(tag)
                    
                    added_count += 1
                    self.stdout.write(f'  Added: {tool.name}')
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'  Error adding {tool_data["name"]}: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nCompleted! Added {added_count} new tools, updated {updated_count} existing tools.'
            )
        )
        
        # Show summary statistics
        total_tools = Tool.objects.count()
        approved_tools = Tool.objects.filter(is_approved=True).count()
        featured_tools = Tool.objects.filter(is_featured=True).count()
        
        self.stdout.write(f'\nDatabase Summary:')
        self.stdout.write(f'  Total tools: {total_tools}')
        self.stdout.write(f'  Approved tools: {approved_tools}')
        self.stdout.write(f'  Featured tools: {featured_tools}')
        self.stdout.write(f'  Categories: {Category.objects.count()}')
