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
    help = 'Add logos to existing tools by uploading to Cloudinary'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be updated without actually updating',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        # Logo mapping for existing tools - using publicly available logos
        tool_logos = {
            'demo': 'https://via.placeholder.com/400x400/4F46E5/FFFFFF?text=Demo',
            'ChatGPT': 'https://cdn.oaistatic.com/_next/static/media/apple-touch-icon.82af6fe1.png',
            'Claude': 'https://claude.ai/images/claude_app_icon.png',
            'Jasper': 'https://www.jasper.ai/hubfs/jasper-favicon-2022.png',
            'Grammarly': 'https://static.grammarly.com/assets/files/efe57d016d9efff36da7884c193b646b/favicon-32x32.png',
            'Notion AI': 'https://www.notion.so/images/favicon.ico',
            'DALL-E 3': 'https://cdn.oaistatic.com/_next/static/media/apple-touch-icon.82af6fe1.png',
            'Midjourney': 'https://cdn.discordapp.com/icons/662267976984297473/a_c72702a2cf4b26f4b2780b6ce4bf1bb7.gif',
            'Stable Diffusion': 'https://stability.ai/favicon.ico',
            'Adobe Firefly': 'https://www.adobe.com/content/dam/shared/images/product-icons/svg/firefly.svg',
            'Leonardo AI': 'https://leonardo.ai/favicon.ico',
            'RunwayML': 'https://runwayml.com/favicon.ico',
            'Pika Labs': 'https://www.pika.art/favicon.ico',
            'Synthesia': 'https://www.synthesia.io/favicon.ico',
            'Luma AI': 'https://lumalabs.ai/favicon.ico',
            'Copy.ai': 'https://www.copy.ai/favicon.ico',
            'Writesonic': 'https://writesonic.com/favicon.ico',
            'Lex': 'https://lex.page/favicon.ico',
            'Rytr': 'https://rytr.me/favicon.ico',
            'Rephrasely': 'https://rephrasely.com/favicon.ico',
            'Superhuman AI': 'https://superhuman.com/favicon.ico',
            'Tome': 'https://tome.app/favicon.ico',
        }
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN - The following tools would be updated:'))
            for tool_name in tool_logos.keys():
                if Tool.objects.filter(name=tool_name).exists():
                    self.stdout.write(f"- {tool_name}")
            return
        
        updated_count = 0
        skipped_count = 0
        error_count = 0
        
        for tool_name, logo_url in tool_logos.items():
            try:
                # Check if tool exists
                try:
                    tool = Tool.objects.get(name=tool_name)
                except Tool.DoesNotExist:
                    self.stdout.write(
                        self.style.WARNING(f'Tool "{tool_name}" not found. Skipping.')
                    )
                    skipped_count += 1
                    continue
                
                # Skip if tool already has a logo
                if tool.logo:
                    self.stdout.write(
                        self.style.WARNING(f'Tool "{tool_name}" already has a logo. Skipping.')
                    )
                    skipped_count += 1
                    continue
                
                # Download and upload logo to Cloudinary
                self.stdout.write(f'Processing logo for {tool_name}...')
                
                # Download the image
                response = requests.get(logo_url, timeout=10)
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
                    
                    # Update the tool with Cloudinary URL
                    tool.logo = upload_result['public_id']
                    tool.save(update_fields=['logo'])
                    
                    updated_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Updated logo for {tool_name}')
                    )
                    
                finally:
                    # Clean up temporary file
                    if os.path.exists(temp_file_path):
                        os.unlink(temp_file_path)
                
            except requests.RequestException as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Failed to download logo for {tool_name}: {e}')
                )
                error_count += 1
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Failed to process logo for {tool_name}: {e}')
                )
                error_count += 1
        
        # Summary
        self.stdout.write(
            self.style.SUCCESS(
                f'\nCompleted! Updated: {updated_count}, Skipped: {skipped_count}, Errors: {error_count}'
            )
        )
        
        if error_count > 0:
            self.stdout.write(
                self.style.WARNING(
                    'Some logos failed to process. You can add them manually in the admin panel.'
                )
            )
