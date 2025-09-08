from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tools.models import Tool, Category
from django.utils.text import slugify
import random


class Command(BaseCommand):
    help = 'Add 50 more AI tools to the database'

    def handle(self, *args, **options):
        self.stdout.write('Adding 50 more AI tools to the database...')
        
        # Get admin user as submitter
        admin_user = User.objects.filter(username='admin').first()
        if not admin_user:
            admin_user = User.objects.create_user(
                username='admin',
                email='admin@example.com',
                first_name='Admin',
                last_name='User',
                is_staff=True,
                is_superuser=True
            )

        # Get existing categories
        categories = {cat.name: cat for cat in Category.objects.all()}

        # Define 50 more AI tools
        tools_data = [
            # Text & Writing Tools
            {
                'name': 'Writesonic',
                'category': 'Text & Writing',
                'short_description': 'AI writing assistant for creating marketing copy, blog posts, and social media content.',
                'description': 'Writesonic is an AI-powered writing tool that helps create high-converting copy for ads, emails, websites, and more. It uses advanced language models to generate content that resonates with your audience and drives engagement.',
                'website_url': 'https://writesonic.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $12.67/month',
                'tags': ['copywriting', 'marketing', 'content-creation', 'ads']
            },
            {
                'name': 'QuillBot',
                'category': 'Text & Writing',
                'short_description': 'AI-powered paraphrasing tool and writing assistant for improving text quality.',
                'description': 'QuillBot is an advanced AI paraphrasing tool that helps writers rewrite and enhance their content. It offers multiple writing modes, grammar checking, plagiarism detection, and summarization features to improve writing quality.',
                'website_url': 'https://quillbot.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium at $9.95/month',
                'tags': ['paraphrasing', 'grammar', 'writing-enhancement', 'plagiarism-check']
            },
            {
                'name': 'Rytr',
                'category': 'Text & Writing',
                'short_description': 'AI writing assistant for creating content in multiple formats and tones.',
                'description': 'Rytr is an AI writing assistant that helps you create high-quality content in just seconds. It supports 40+ languages and 30+ tones, making it perfect for blogs, emails, social media posts, and more.',
                'website_url': 'https://rytr.me',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Saver at $9/month, Unlimited at $29/month',
                'tags': ['content-writing', 'multilingual', 'tone-variation', 'blogs']
            },
            {
                'name': 'Copy.ai',
                'category': 'Text & Writing',
                'short_description': 'AI copywriter that helps create marketing copy, product descriptions, and creative content.',
                'description': 'Copy.ai is an AI-powered copywriting tool that helps businesses and individuals create compelling marketing copy. It offers templates for various use cases including social media posts, email campaigns, product descriptions, and blog content.',
                'website_url': 'https://copy.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $36/month',
                'tags': ['copywriting', 'marketing-copy', 'templates', 'product-descriptions']
            },
            {
                'name': 'Wordtune',
                'category': 'Text & Writing',
                'short_description': 'AI writing companion that helps rewrite and improve your text for clarity and impact.',
                'description': 'Wordtune is an AI writing companion that helps you say exactly what you mean through clear, compelling, and authentic writing. It offers suggestions to rewrite sentences, change tone, and improve clarity.',
                'website_url': 'https://wordtune.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium at $9.99/month',
                'tags': ['text-improvement', 'rewriting', 'clarity', 'tone-adjustment']
            },

            # Image Generation Tools
            {
                'name': 'Artbreeder',
                'category': 'Image Generation',
                'short_description': 'AI-powered image creation and manipulation tool for generating unique artwork.',
                'description': 'Artbreeder is a collaborative AI art platform that allows users to create and modify images using machine learning. Users can blend images, adjust features, and create unique portraits, landscapes, and abstract art.',
                'website_url': 'https://artbreeder.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Starter at $8.99/month',
                'tags': ['art-creation', 'image-blending', 'collaborative', 'portraits']
            },
            {
                'name': 'NightCafe',
                'category': 'Image Generation',
                'short_description': 'AI art generator with multiple algorithms for creating stunning digital artwork.',
                'description': 'NightCafe is an AI art generator that uses various algorithms to create stunning artwork from text prompts. It offers multiple creation methods including neural style transfer, VQGAN+CLIP, and Stable Diffusion.',
                'website_url': 'https://nightcafe.studio',
                'pricing_model': 'freemium',
                'pricing_details': 'Free credits daily, AI Beginner at $5.99/month',
                'tags': ['ai-art', 'neural-style-transfer', 'text-to-art', 'community']
            },
            {
                'name': 'DeepAI',
                'category': 'Image Generation',
                'short_description': 'AI platform offering various image generation and enhancement tools.',
                'description': 'DeepAI provides a suite of AI tools for image generation, enhancement, and manipulation. It includes text-to-image generation, image upscaling, background removal, and various artistic style transfers.',
                'website_url': 'https://deepai.org',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $4.99/month',
                'tags': ['image-enhancement', 'upscaling', 'style-transfer', 'api-access']
            },
            {
                'name': 'Lexica',
                'category': 'Image Generation',
                'short_description': 'Stable Diffusion search engine and image generator with prompt inspiration.',
                'description': 'Lexica is a search engine for Stable Diffusion artwork that also serves as an image generator. It helps users discover prompts, explore AI-generated art, and create their own images using Stable Diffusion.',
                'website_url': 'https://lexica.art',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Starter at $8/month',
                'tags': ['stable-diffusion', 'prompt-discovery', 'art-search', 'inspiration']
            },
            {
                'name': 'Craiyon',
                'category': 'Image Generation',
                'short_description': 'Free AI image generator that creates images from text descriptions.',
                'description': 'Craiyon (formerly DALL-E mini) is a free AI image generator that creates images from text descriptions. It\'s accessible to everyone and generates multiple image variations from a single prompt.',
                'website_url': 'https://craiyon.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free with ads, Supporter at $5/month, Professional at $20/month',
                'tags': ['free-generator', 'text-to-image', 'accessible', 'multiple-variations']
            },

            # Video & Animation Tools
            {
                'name': 'Fliki',
                'category': 'Video & Animation',
                'short_description': 'AI video creation platform that turns text into videos with realistic voices.',
                'description': 'Fliki is an AI-powered video creation tool that transforms text into videos with lifelike voiceovers. It offers a vast library of stock media, realistic AI voices in multiple languages, and easy-to-use editing features.',
                'website_url': 'https://fliki.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Basic at $21/month',
                'tags': ['text-to-video', 'ai-voiceover', 'stock-media', 'multilingual']
            },
            {
                'name': 'Pictory',
                'category': 'Video & Animation',
                'short_description': 'AI video creation platform for turning scripts and articles into engaging videos.',
                'description': 'Pictory uses AI to automatically create short, highly-engaging videos from long-form content such as webinars, podcasts, and articles. It\'s perfect for creating social media content, sales videos, and marketing materials.',
                'website_url': 'https://pictory.ai',
                'pricing_model': 'paid',
                'pricing_details': 'Starter at $19/month, Professional at $39/month',
                'tags': ['content-repurposing', 'social-media-videos', 'script-to-video', 'marketing']
            },
            {
                'name': 'InVideo',
                'category': 'Video & Animation',
                'short_description': 'AI-powered video creation platform with templates and automated editing features.',
                'description': 'InVideo is an online video creation platform that uses AI to help users create professional videos quickly. It offers thousands of templates, automated voiceovers, and intelligent editing suggestions.',
                'website_url': 'https://invideo.io',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Business at $15/month, Unlimited at $30/month',
                'tags': ['video-templates', 'automated-editing', 'professional-videos', 'marketing-videos']
            },
            {
                'name': 'Wav2Lip',
                'category': 'Video & Animation',
                'short_description': 'AI tool for lip-syncing any video to any audio with high accuracy.',
                'description': 'Wav2Lip is an AI model that can accurately lip-sync videos to any target audio. It\'s particularly useful for dubbing, creating personalized video messages, and content localization across different languages.',
                'website_url': 'https://github.com/Rudrabha/Wav2Lip',
                'pricing_model': 'free',
                'pricing_details': 'Open source, free to use',
                'tags': ['lip-sync', 'dubbing', 'open-source', 'video-audio-sync']
            },
            {
                'name': 'D-ID',
                'category': 'Video & Animation',
                'short_description': 'AI platform for creating talking head videos from photos and text.',
                'description': 'D-ID creates AI-generated videos featuring talking heads from still images. It\'s used for creating personalized video messages, digital avatars, and interactive presentations with realistic facial animations.',
                'website_url': 'https://d-id.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Lite at $5.99/month',
                'tags': ['talking-heads', 'photo-animation', 'digital-avatars', 'presentations']
            },

            # Voice & Audio Tools
            {
                'name': 'Speechify',
                'category': 'Voice & Audio',
                'short_description': 'AI text-to-speech app that reads any text aloud with natural voices.',
                'description': 'Speechify is a leading text-to-speech app that uses AI to read any text aloud with natural-sounding voices. It helps with reading comprehension, multitasking, and accessibility across various platforms.',
                'website_url': 'https://speechify.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium at $139/year',
                'tags': ['text-to-speech', 'accessibility', 'natural-voices', 'reading-assistance']
            },
            {
                'name': 'Resemble AI',
                'category': 'Voice & Audio',
                'short_description': 'AI voice generation platform for creating custom synthetic voices.',
                'description': 'Resemble AI allows users to create custom AI voices by cloning existing voices or generating entirely new ones. It\'s used for voiceovers, audiobooks, games, and personalized audio content.',
                'website_url': 'https://resemble.ai',
                'pricing_model': 'paid',
                'pricing_details': 'Basic at $0.006 per second, Pro features available',
                'tags': ['voice-cloning', 'custom-voices', 'voiceovers', 'synthetic-speech']
            },
            {
                'name': 'Podcastle',
                'category': 'Voice & Audio',
                'short_description': 'AI-powered podcast creation platform with editing and enhancement tools.',
                'description': 'Podcastle is an all-in-one podcast creation platform that uses AI for recording, editing, and enhancing audio content. It includes features like background noise removal, voice enhancement, and automated transcription.',
                'website_url': 'https://podcastle.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $11.99/month',
                'tags': ['podcast-creation', 'audio-editing', 'noise-removal', 'transcription']
            },
            {
                'name': 'Cleanvoice',
                'category': 'Voice & Audio',
                'short_description': 'AI audio editing tool that removes filler words, background noise, and dead air.',
                'description': 'Cleanvoice uses AI to automatically edit audio recordings by removing filler words (um, ah), background noise, dead air, and mouth sounds. It\'s perfect for podcasters, content creators, and audio professionals.',
                'website_url': 'https://cleanvoice.ai',
                'pricing_model': 'paid',
                'pricing_details': 'Pay per use, $0.33 per hour of audio',
                'tags': ['audio-cleaning', 'filler-removal', 'podcast-editing', 'automated-editing']
            },
            {
                'name': 'Boomy',
                'category': 'Voice & Audio',
                'short_description': 'AI music generation platform for creating original songs in seconds.',
                'description': 'Boomy uses AI to help users create original music in seconds, even with no musical experience. Users can generate songs, customize them, and submit them to streaming platforms to earn revenue.',
                'website_url': 'https://boomy.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Creator at $2.99/month',
                'tags': ['music-generation', 'original-songs', 'streaming-platforms', 'no-experience-needed']
            },

            # Code & Development Tools
            {
                'name': 'Tabnine',
                'category': 'Code & Development',
                'short_description': 'AI code completion assistant supporting multiple programming languages.',
                'description': 'Tabnine is an AI-powered code completion assistant that helps developers write code faster and with fewer errors. It supports over 30 programming languages and integrates with popular IDEs.',
                'website_url': 'https://tabnine.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $12/month',
                'tags': ['code-completion', 'multiple-languages', 'ide-integration', 'productivity']
            },
            {
                'name': 'Amazon CodeWhisperer',
                'category': 'Code & Development',
                'short_description': 'AI coding companion that generates code suggestions based on comments and existing code.',
                'description': 'Amazon CodeWhisperer is an AI coding companion that provides real-time code suggestions based on your comments and existing code. It supports multiple programming languages and integrates with popular IDEs.',
                'website_url': 'https://aws.amazon.com/codewhisperer/',
                'pricing_model': 'freemium',
                'pricing_details': 'Free for individual use, Professional at $19/month',
                'tags': ['amazon', 'code-suggestions', 'real-time', 'aws-integration']
            },
            {
                'name': 'Sourcegraph Cody',
                'category': 'Code & Development',
                'short_description': 'AI coding assistant that understands your codebase for better suggestions.',
                'description': 'Sourcegraph Cody is an AI coding assistant that understands your entire codebase to provide intelligent code completions, explanations, and refactoring suggestions. It works with any code host and IDE.',
                'website_url': 'https://sourcegraph.com/cody',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $9/month',
                'tags': ['codebase-understanding', 'intelligent-completions', 'refactoring', 'explanations']
            },
            {
                'name': 'DeepCode',
                'category': 'Code & Development',
                'short_description': 'AI-powered static code analysis for finding bugs and security vulnerabilities.',
                'description': 'DeepCode (now part of Snyk) uses AI to analyze code and find bugs, security vulnerabilities, and performance issues. It provides intelligent suggestions for code improvements and best practices.',
                'website_url': 'https://snyk.io',
                'pricing_model': 'freemium',
                'pricing_details': 'Free for open source, Team plans available',
                'tags': ['static-analysis', 'bug-detection', 'security', 'code-quality']
            },
            {
                'name': 'Mintlify',
                'category': 'Code & Development',
                'short_description': 'AI-powered documentation generator that creates docs from your code.',
                'description': 'Mintlify uses AI to automatically generate beautiful, comprehensive documentation from your code. It analyzes your codebase and creates clear, well-structured documentation that stays up-to-date.',
                'website_url': 'https://mintlify.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Growth at $25/month',
                'tags': ['documentation', 'auto-generation', 'code-analysis', 'beautiful-docs']
            },

            # Business & Productivity Tools
            {
                'name': 'Notion',
                'category': 'Business & Productivity',
                'short_description': 'All-in-one workspace with AI features for notes, databases, and collaboration.',
                'description': 'Notion is a comprehensive workspace that combines notes, databases, kanban boards, wikis, and more. With AI integration, it helps with content creation, data analysis, and workflow automation.',
                'website_url': 'https://notion.so',
                'pricing_model': 'freemium',
                'pricing_details': 'Free for personal use, Plus at $8/month per user',
                'tags': ['workspace', 'databases', 'collaboration', 'all-in-one']
            },
            {
                'name': 'Reclaim.ai',
                'category': 'Business & Productivity',
                'short_description': 'AI calendar scheduling assistant that protects time for important work.',
                'description': 'Reclaim.ai is an AI-powered calendar assistant that automatically schedules tasks, habits, and meetings to optimize productivity. It protects time for important work while maintaining work-life balance.',
                'website_url': 'https://reclaim.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Starter at $8/month',
                'tags': ['calendar-management', 'task-scheduling', 'productivity', 'work-life-balance']
            },
            {
                'name': 'Clockify AI',
                'category': 'Business & Productivity',
                'short_description': 'AI-enhanced time tracking and project management tool.',
                'description': 'Clockify uses AI to automatically track time, categorize activities, and provide insights into productivity patterns. It helps teams manage projects, track billable hours, and optimize workflows.',
                'website_url': 'https://clockify.me',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Basic at $3.99/month per user',
                'tags': ['time-tracking', 'project-management', 'productivity-insights', 'billable-hours']
            },
            {
                'name': 'Superhuman',
                'category': 'Business & Productivity',
                'short_description': 'AI-powered email client that helps users achieve inbox zero faster.',
                'description': 'Superhuman is the fastest email experience ever made, powered by AI. It provides intelligent email sorting, smart compose features, and advanced productivity tools to help users manage their inbox efficiently.',
                'website_url': 'https://superhuman.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Individual at $30/month, Team at $25/month per user',
                'tags': ['email-client', 'inbox-zero', 'productivity', 'smart-compose']
            },
            {
                'name': 'Brain.fm',
                'category': 'Business & Productivity',
                'short_description': 'AI-generated music designed to enhance focus, relaxation, and productivity.',
                'description': 'Brain.fm creates AI-generated music scientifically designed to enhance cognitive states like focus, relaxation, and creativity. It\'s used by professionals and students to improve productivity and mental performance.',
                'website_url': 'https://brain.fm',
                'pricing_model': 'subscription',
                'pricing_details': 'Monthly at $6.95, Annual at $49.99',
                'tags': ['focus-music', 'productivity-enhancement', 'cognitive-states', 'scientifically-designed']
            },

            # Data & Analytics Tools
            {
                'name': 'MonkeyLearn',
                'category': 'Data & Analytics',
                'short_description': 'No-code AI platform for text analysis and data extraction.',
                'description': 'MonkeyLearn is a no-code AI platform that helps businesses analyze and extract insights from text data. It offers pre-built models for sentiment analysis, topic classification, and keyword extraction.',
                'website_url': 'https://monkeylearn.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Team at $299/month',
                'tags': ['text-analysis', 'no-code', 'sentiment-analysis', 'data-extraction']
            },
            {
                'name': 'Alteryx',
                'category': 'Data & Analytics',
                'short_description': 'Self-service data analytics platform with AI and machine learning capabilities.',
                'description': 'Alteryx provides a self-service data analytics platform that enables users to prepare, blend, and analyze data using AI and machine learning. It empowers business analysts to perform advanced analytics without coding.',
                'website_url': 'https://alteryx.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Designer Desktop at $5,195/year, Server pricing available',
                'tags': ['data-preparation', 'self-service-analytics', 'no-code', 'machine-learning']
            },
            {
                'name': 'Sisense',
                'category': 'Data & Analytics',
                'short_description': 'AI-driven business intelligence platform for complex data analysis.',
                'description': 'Sisense is an AI-driven business intelligence platform that simplifies complex data analysis. It automatically finds insights, creates visualizations, and provides natural language queries for data exploration.',
                'website_url': 'https://sisense.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Custom enterprise pricing',
                'tags': ['business-intelligence', 'automatic-insights', 'natural-language-queries', 'enterprise']
            },
            {
                'name': 'Prophet',
                'category': 'Data & Analytics',
                'short_description': 'Open-source forecasting tool by Facebook for time series prediction.',
                'description': 'Prophet is an open-source forecasting procedure developed by Facebook for generating high-quality forecasts for time series data. It\'s designed to handle missing data, trend changes, and seasonal effects automatically.',
                'website_url': 'https://facebook.github.io/prophet/',
                'pricing_model': 'free',
                'pricing_details': 'Open source, free to use',
                'tags': ['forecasting', 'time-series', 'open-source', 'facebook']
            },
            {
                'name': 'Qlik Sense',
                'category': 'Data & Analytics',
                'short_description': 'Self-service business intelligence platform with AI-powered insights.',
                'description': 'Qlik Sense is a self-service business intelligence platform that uses AI to help users discover insights from their data. It provides associative analytics, natural language processing, and automated insights generation.',
                'website_url': 'https://qlik.com/products/qlik-sense',
                'pricing_model': 'subscription',
                'pricing_details': 'Professional at $30/month per user, Enterprise pricing available',
                'tags': ['self-service-bi', 'associative-analytics', 'automated-insights', 'natural-language']
            },

            # Research & Education Tools
            {
                'name': 'Scite',
                'category': 'Research & Education',
                'short_description': 'AI platform that analyzes research paper citations to show how they are used.',
                'description': 'Scite is a platform that uses AI to analyze how research papers are cited, showing whether they support, contradict, or simply mention the cited work. It helps researchers understand the credibility and impact of scientific papers.',
                'website_url': 'https://scite.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Individual at $12/month',
                'tags': ['citation-analysis', 'research-credibility', 'scientific-papers', 'impact-assessment']
            },
            {
                'name': 'Mendeley',
                'category': 'Research & Education',
                'short_description': 'Reference management tool with AI-powered research recommendations.',
                'description': 'Mendeley is a reference manager and academic social network that uses AI to suggest relevant papers, organize research libraries, and facilitate collaboration among researchers worldwide.',
                'website_url': 'https://mendeley.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium features for institutions',
                'tags': ['reference-management', 'research-recommendations', 'academic-network', 'collaboration']
            },
            {
                'name': 'Zotero',
                'category': 'Research & Education',
                'short_description': 'Free research tool with AI features for collecting and organizing sources.',
                'description': 'Zotero is a free, easy-to-use research tool that helps you collect, organize, cite, and share research sources. With AI enhancements, it automatically detects and saves citations from web pages and PDFs.',
                'website_url': 'https://zotero.org',
                'pricing_model': 'freemium',
                'pricing_details': 'Free with 300MB storage, Unlimited at $120/year',
                'tags': ['research-tool', 'citation-management', 'source-organization', 'free']
            },
            {
                'name': 'Explain Paper',
                'category': 'Research & Education',
                'short_description': 'AI tool that simplifies complex research papers with explanations and summaries.',
                'description': 'Explain Paper uses AI to make research papers more accessible by providing explanations of complex concepts, generating summaries, and highlighting key points. It\'s designed to help students and researchers understand difficult academic content.',
                'website_url': 'https://explainpaper.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium features in development',
                'tags': ['paper-explanation', 'research-accessibility', 'academic-summaries', 'concept-clarification']
            },
            {
                'name': 'SciSpace',
                'category': 'Research & Education',
                'short_description': 'AI research assistant for discovering, reading, and understanding scientific papers.',
                'description': 'SciSpace (formerly Typeset) is an AI-powered research assistant that helps users discover relevant papers, understand complex concepts, and extract key insights from scientific literature through interactive features.',
                'website_url': 'https://scispace.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium at $12/month',
                'tags': ['research-assistant', 'paper-discovery', 'concept-understanding', 'interactive-features']
            },

            # Design & Creative Tools
            {
                'name': 'Framer',
                'category': 'Design & Creative',
                'short_description': 'AI-enhanced design tool for creating interactive prototypes and websites.',
                'description': 'Framer is a design tool that uses AI to help create interactive prototypes, websites, and user interfaces. It offers AI-powered design suggestions, automatic responsive design, and advanced animation capabilities.',
                'website_url': 'https://framer.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Mini at $5/month, Basic at $15/month',
                'tags': ['prototyping', 'web-design', 'interactive-design', 'responsive']
            },
            {
                'name': 'Uizard',
                'category': 'Design & Creative',
                'short_description': 'AI-powered design tool that transforms sketches and wireframes into digital designs.',
                'description': 'Uizard uses AI to transform hand-drawn sketches, screenshots, and wireframes into editable digital designs. It helps designers and non-designers quickly create app mockups and web interfaces.',
                'website_url': 'https://uizard.io',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $12/month',
                'tags': ['sketch-to-digital', 'mockup-creation', 'wireframe-conversion', 'design-automation']
            },
            {
                'name': 'Gamma',
                'category': 'Design & Creative',
                'short_description': 'AI-powered presentation maker that creates beautiful slides from text prompts.',
                'description': 'Gamma is an AI-powered presentation tool that creates beautiful, professional presentations from simple text prompts. It handles design, layout, and formatting automatically while maintaining brand consistency.',
                'website_url': 'https://gamma.app',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Plus at $8/month',
                'tags': ['presentation-creation', 'auto-design', 'brand-consistency', 'text-to-slides']
            },
            {
                'name': 'Beautiful.AI',
                'category': 'Design & Creative',
                'short_description': 'AI presentation software that automatically applies design best practices.',
                'description': 'Beautiful.AI is a presentation software that uses AI to automatically apply design best practices as you create slides. It ensures professional-looking presentations with consistent formatting and intelligent layout suggestions.',
                'website_url': 'https://beautiful.ai',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $12/month',
                'tags': ['presentation-software', 'auto-formatting', 'design-best-practices', 'intelligent-layout']
            },
            {
                'name': 'Khroma',
                'category': 'Design & Creative',
                'short_description': 'AI color tool that learns your preferences to generate perfect color palettes.',
                'description': 'Khroma is an AI color tool that learns your color preferences and generates unlimited color palettes based on your taste. It helps designers discover new color combinations and maintain consistent brand colors.',
                'website_url': 'https://khroma.co',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Premium features for advanced users',
                'tags': ['color-palettes', 'preference-learning', 'brand-colors', 'design-tools']
            },

            # Customer Service Tools
            {
                'name': 'Drift',
                'category': 'Customer Service',
                'short_description': 'Conversational AI platform for sales and customer service automation.',
                'description': 'Drift is a conversational AI platform that helps businesses qualify leads, book meetings, and provide customer support through intelligent chatbots and automated workflows.',
                'website_url': 'https://drift.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Starter at $2,500/month',
                'tags': ['conversational-ai', 'lead-qualification', 'chatbots', 'sales-automation']
            },
            {
                'name': 'Ada',
                'category': 'Customer Service',
                'short_description': 'AI-powered customer service platform for automated support across channels.',
                'description': 'Ada is an AI-powered customer service platform that automates support across multiple channels including chat, email, and social media. It uses natural language processing to understand and resolve customer inquiries.',
                'website_url': 'https://ada.cx',
                'pricing_model': 'subscription',
                'pricing_details': 'Custom enterprise pricing based on interactions',
                'tags': ['automated-support', 'multi-channel', 'natural-language-processing', 'enterprise']
            },
            {
                'name': 'Crisp',
                'category': 'Customer Service',
                'short_description': 'All-in-one customer messaging platform with AI-powered features.',
                'description': 'Crisp is a customer messaging platform that combines live chat, email, and social media messaging with AI-powered features like automated responses, sentiment analysis, and customer journey tracking.',
                'website_url': 'https://crisp.chat',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $25/month per website',
                'tags': ['customer-messaging', 'live-chat', 'sentiment-analysis', 'journey-tracking']
            },
            {
                'name': 'Tidio',
                'category': 'Customer Service',
                'short_description': 'Live chat and chatbot platform with AI-powered customer support automation.',
                'description': 'Tidio combines live chat and chatbots to provide seamless customer support. Its AI features include automated responses, visitor tracking, and intelligent routing to help businesses provide better customer service.',
                'website_url': 'https://tidio.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Starter at $18/month',
                'tags': ['live-chat', 'chatbots', 'visitor-tracking', 'intelligent-routing']
            },
            {
                'name': 'Help Scout',
                'category': 'Customer Service',
                'short_description': 'Customer support platform with AI-powered automation and insights.',
                'description': 'Help Scout is a customer support platform that uses AI to automate routine tasks, provide conversation insights, and help teams deliver personalized support experiences at scale.',
                'website_url': 'https://helpscout.com',
                'pricing_model': 'subscription',
                'pricing_details': 'Standard at $20/month per user, Plus at $40/month per user',
                'tags': ['customer-support', 'automation', 'conversation-insights', 'personalized-support']
            },

            # Additional AI Tools across various categories
            {
                'name': 'Loom',
                'category': 'Business & Productivity',
                'short_description': 'AI-enhanced screen recording tool for creating instructional and communication videos.',
                'description': 'Loom is a video messaging tool that uses AI to automatically generate transcripts, create video summaries, and provide insights into video engagement. It\'s perfect for remote communication and training.',
                'website_url': 'https://loom.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Business at $8/month per creator',
                'tags': ['screen-recording', 'video-messaging', 'transcription', 'engagement-insights']
            },
            {
                'name': 'Tome',
                'category': 'Design & Creative',
                'short_description': 'AI-powered storytelling platform for creating presentations and narratives.',
                'description': 'Tome uses AI to help users create compelling presentations and stories. It automatically generates content, suggests layouts, and creates cohesive narratives from simple prompts or outlines.',
                'website_url': 'https://tome.app',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Pro at $8/month',
                'tags': ['storytelling', 'presentation-creation', 'narrative-generation', 'auto-layout']
            },
            {
                'name': 'Superhuman AI',
                'category': 'Text & Writing',
                'short_description': 'AI writing assistant integrated into email for faster, better communication.',
                'description': 'Superhuman AI helps users write better emails faster with AI-powered suggestions, tone adjustment, and smart composition features. It integrates seamlessly with the Superhuman email client.',
                'website_url': 'https://superhuman.com/ai',
                'pricing_model': 'subscription',
                'pricing_details': 'Included with Superhuman subscription at $30/month',
                'tags': ['email-writing', 'tone-adjustment', 'smart-composition', 'communication']
            },
            {
                'name': 'Lex',
                'category': 'Text & Writing',
                'short_description': 'AI-powered word processor designed for writers and content creators.',
                'description': 'Lex is an AI-powered word processor that helps writers overcome writer\'s block, generate ideas, and improve their writing. It offers intelligent suggestions and seamless AI integration throughout the writing process.',
                'website_url': 'https://lex.page',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, subscription options in development',
                'tags': ['word-processor', 'writers-block', 'idea-generation', 'writing-improvement']
            },
            {
                'name': 'Rephrasely',
                'category': 'Text & Writing',
                'short_description': 'AI paraphrasing tool with multiple modes for rewriting and improving text.',
                'description': 'Rephrasely is an AI paraphrasing tool that offers 20+ modes for rewriting text, including formal, casual, creative, and academic styles. It helps users avoid plagiarism and improve writing quality.',
                'website_url': 'https://rephrasely.com',
                'pricing_model': 'freemium',
                'pricing_details': 'Free tier available, Monthly at $7.99, Yearly at $59.99',
                'tags': ['paraphrasing', 'multiple-modes', 'plagiarism-avoidance', 'style-variation']
            }
        ]

        # Add tools to database
        added_count = 0
        updated_count = 0
        
        for tool_data in tools_data:
            try:
                category = categories.get(tool_data['category'])
                if not category:
                    self.stdout.write(
                        self.style.WARNING(f'Category "{tool_data["category"]}" not found for {tool_data["name"]}')
                    )
                    continue
                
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
                        is_featured=random.choice([True, False, False]),  # 33% chance of being featured
                        views_count=random.randint(25, 800)  # Add realistic view counts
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
        
        # Show category breakdown
        self.stdout.write(f'\nCategory Breakdown:')
        for category in Category.objects.all():
            count = category.get_tools_count()
            self.stdout.write(f'  {category.name}: {count} tools')
