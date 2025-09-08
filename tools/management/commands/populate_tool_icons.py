import os
import requests
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
from tools.models import Tool
from urllib.parse import urlparse
import time
from PIL import Image
import io
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class Command(BaseCommand):
    help = 'Populate tool icons by fetching them from various sources'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force update icons even if they already exist'
        )

    def handle(self, *args, **options):
        self.stdout.write('Starting to populate tool icons...')
        
        # Filter tools that need icons
        if options['force']:
            tools = Tool.objects.all()
            self.stdout.write(f'Force mode: Processing all {tools.count()} tools')
        else:
            tools = Tool.objects.filter(logo__isnull=True) | Tool.objects.filter(logo='')
            self.stdout.write(f'Processing {tools.count()} tools without icons')

        # Predefined icon mapping for known tools - using more reliable sources
        icon_mappings = {
            'tableau': 'https://tableau.com/favicon.ico',
            'zapier': 'https://zapier.com/favicon.ico',
            'opencv': 'https://opencv.org/favicon.ico',
            'tensorflow': 'https://tensorflow.org/favicon.ico',
            'openai': 'https://openai.com/favicon.ico',
            'chatgpt': 'https://openai.com/favicon.ico',
            'gpt-4': 'https://openai.com/favicon.ico',
        }

        for tool in tools:
            try:
                self.stdout.write(f'Processing: {tool.name}')
                
                # Skip if already has logo and not force mode
                if tool.logo and not options['force']:
                    self.stdout.write(f'  Skipping {tool.name} - already has logo')
                    continue
                
                icon_url = None
                
                # Method 1: Check predefined mappings
                tool_key = self.get_tool_key(tool)
                if tool_key in icon_mappings:
                    icon_url = icon_mappings[tool_key]
                    self.stdout.write(f'  Found predefined icon for {tool.name}')
                
                # Method 2: Try favicon from website
                if not icon_url:
                    icon_url = self.get_favicon_url(tool.website_url)
                    if icon_url:
                        self.stdout.write(f'  Found favicon for {tool.name}')
                
                # Method 3: Try ClearBit API (company logos)
                if not icon_url:
                    domain = self.extract_domain(tool.website_url)
                    if domain:
                        clearbit_url = f'https://logo.clearbit.com/{domain}?size=256'
                        if self.check_url_exists(clearbit_url):
                            icon_url = clearbit_url
                            self.stdout.write(f'  Found ClearBit logo for {tool.name}')
                
                if icon_url:
                    success = self.download_and_save_icon(tool, icon_url)
                    if success:
                        self.stdout.write(
                            self.style.SUCCESS(f'  ✓ Successfully added icon for {tool.name}')
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'  ⚠ Failed to download icon for {tool.name}')
                        )
                else:
                    self.stdout.write(
                        self.style.WARNING(f'  ⚠ No icon found for {tool.name}')
                    )
                
                # Small delay to be respectful to external services
                time.sleep(0.5)
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'  ✗ Error processing {tool.name}: {str(e)}')
                )
        
        self.stdout.write(self.style.SUCCESS('Tool icon population complete!'))

    def get_tool_key(self, tool):
        """Generate a key for tool mapping based on name and website"""
        # Check name first
        name_key = tool.name.lower().replace(' ', '').replace('-', '')
        for key in ['copy.ai', 'tableau', 'zapier', 'opencv', 'tensorflow']:
            if key in name_key or key.replace('.', '') in name_key:
                return key
        
        # Check if it's an OpenAI product
        if any(term in name_key for term in ['openai', 'gpt', 'chatgpt']):
            return 'openai'
        
        # Extract domain from website
        domain = self.extract_domain(tool.website_url)
        if domain:
            domain_clean = domain.replace('www.', '').replace('.com', '').replace('.org', '')
            if domain_clean in ['copy.ai', 'tableau', 'zapier', 'opencv', 'tensorflow', 'openai']:
                return domain_clean
        
        return name_key

    def extract_domain(self, url):
        """Extract domain from URL"""
        try:
            parsed_url = urlparse(url)
            return parsed_url.netloc.replace('www.', '')
        except:
            return None

    def get_favicon_url(self, website_url):
        """Try to get favicon from website"""
        try:
            domain = self.extract_domain(website_url)
            if domain:
                # Try common favicon paths
                favicon_urls = [
                    f'https://{domain}/favicon.ico',
                    f'https://{domain}/favicon.png',
                    f'https://{domain}/apple-touch-icon.png',
                    f'https://{domain}/android-chrome-192x192.png',
                ]
                
                for favicon_url in favicon_urls:
                    if self.check_url_exists(favicon_url):
                        return favicon_url
        except:
            pass
        return None

    def check_url_exists(self, url):
        """Check if URL exists and returns an image"""
        try:
            response = requests.head(url, timeout=5, allow_redirects=True, verify=False)
            content_type = response.headers.get('content-type', '')
            return response.status_code == 200 and ('image' in content_type or 'svg' in content_type)
        except:
            return False

    def download_and_save_icon(self, tool, icon_url):
        """Download icon and save to tool"""
        try:
            response = requests.get(icon_url, timeout=10, verify=False)
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                
                # Handle SVG files specially
                if 'svg' in content_type or icon_url.endswith('.svg'):
                    filename = f'{tool.slug}_logo.svg'
                    tool.logo.save(
                        filename,
                        ContentFile(response.content),
                        save=True
                    )
                    return True
                else:
                    # Handle regular image files
                    try:
                        # Try to process as image to ensure it's valid
                        image = Image.open(io.BytesIO(response.content))
                        
                        # Convert to RGB if necessary (for PNG with transparency)
                        if image.mode in ('RGBA', 'LA', 'P'):
                            background = Image.new('RGB', image.size, (255, 255, 255))
                            if image.mode == 'P':
                                image = image.convert('RGBA')
                            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                            image = background
                        
                        # Resize if too large
                        if image.width > 512 or image.height > 512:
                            image.thumbnail((512, 512), Image.Resampling.LANCZOS)
                        
                        # Save as PNG
                        img_buffer = io.BytesIO()
                        image.save(img_buffer, format='PNG', quality=95)
                        img_buffer.seek(0)
                        
                        filename = f'{tool.slug}_logo.png'
                        tool.logo.save(
                            filename,
                            ContentFile(img_buffer.getvalue()),
                            save=True
                        )
                        return True
                        
                    except Exception as img_error:
                        # If image processing fails, save as-is
                        filename = f'{tool.slug}_logo.png'
                        tool.logo.save(
                            filename,
                            ContentFile(response.content),
                            save=True
                        )
                        return True
                        
        except Exception as e:
            self.stdout.write(f'    Error downloading {icon_url}: {str(e)}')
        return False
