import os
import requests
from django.core.management.base import BaseCommand
from django.conf import settings
from tools.models import Tool, UserProfile
from django.core.files.base import ContentFile
import cloudinary
import cloudinary.uploader
from urllib.parse import urlparse


class Command(BaseCommand):
    help = 'Migrate existing images from local storage to Cloudinary'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be migrated without actually doing it'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force migration even if images already exist in Cloudinary'
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        force = options['force']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No actual migration will occur'))
        
        self.stdout.write('Starting migration of existing images to Cloudinary...')
        
        # Check Cloudinary configuration
        if not all([
            settings.CLOUDINARY_STORAGE.get('CLOUD_NAME'),
            settings.CLOUDINARY_STORAGE.get('API_KEY'),
            settings.CLOUDINARY_STORAGE.get('API_SECRET')
        ]):
            self.stdout.write(
                self.style.ERROR(
                    'Cloudinary configuration is incomplete. Please set CLOUDINARY_CLOUD_NAME, '
                    'CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET in your environment variables.'
                )
            )
            return
        
        # Migrate Tool logos
        self.stdout.write('\\n=== Migrating Tool Logos ===')
        tools_migrated = 0
        tools_failed = 0
        
        tools_with_logos = Tool.objects.exclude(logo__isnull=True).exclude(logo__exact='')
        self.stdout.write(f'Found {tools_with_logos.count()} tools with logos')
        
        for tool in tools_with_logos:
            try:
                # Skip if already a Cloudinary URL and not forcing
                if 'cloudinary.com' in str(tool.logo) and not force:
                    self.stdout.write(f'  Skipping {tool.name} - already on Cloudinary')
                    continue
                
                self.stdout.write(f'Processing: {tool.name}')
                
                if dry_run:
                    self.stdout.write(f'  Would migrate: {tool.logo}')
                    tools_migrated += 1
                    continue
                
                # Get the current logo path/URL
                logo_path = str(tool.logo)
                
                # Handle local file paths
                if not logo_path.startswith('http'):
                    # It's a local file
                    full_path = os.path.join(settings.MEDIA_ROOT, logo_path)
                    if os.path.exists(full_path):
                        # Upload local file to Cloudinary
                        result = cloudinary.uploader.upload(
                            full_path,
                            folder='ai_tools_directory/tool_logos',
                            public_id=f'tool_{tool.id}_{tool.slug}',
                            overwrite=force,
                            transformation={
                                'width': 400,
                                'height': 400,
                                'crop': 'limit',
                                'quality': 'auto:good'
                            }
                        )
                        
                        # Update the model with Cloudinary URL
                        tool.logo = result['public_id']
                        tool.save()
                        
                        self.stdout.write(f'  ✓ Migrated local file: {tool.name}')
                        tools_migrated += 1
                    else:
                        self.stdout.write(f'  ⚠ Local file not found: {full_path}')
                        tools_failed += 1
                else:
                    # It's already a URL (might be external)
                    if 'cloudinary.com' not in logo_path:
                        # External URL - download and upload to Cloudinary
                        try:
                            response = requests.get(logo_path, timeout=10)
                            if response.status_code == 200:
                                # Get file extension from URL or content type
                                parsed_url = urlparse(logo_path)
                                file_extension = os.path.splitext(parsed_url.path)[1] or '.png'
                                
                                result = cloudinary.uploader.upload(
                                    logo_path,
                                    folder='ai_tools_directory/tool_logos',
                                    public_id=f'tool_{tool.id}_{tool.slug}',
                                    overwrite=force,
                                    transformation={
                                        'width': 400,
                                        'height': 400,
                                        'crop': 'limit',
                                        'quality': 'auto:good'
                                    }
                                )
                                
                                # Update the model with Cloudinary public_id
                                tool.logo = result['public_id']
                                tool.save()
                                
                                self.stdout.write(f'  ✓ Migrated external URL: {tool.name}')
                                tools_migrated += 1
                            else:
                                self.stdout.write(f'  ⚠ Could not download: {logo_path} (HTTP {response.status_code})')
                                tools_failed += 1
                        except Exception as e:
                            self.stdout.write(f'  ✗ Error downloading {logo_path}: {str(e)}')
                            tools_failed += 1
                    else:
                        self.stdout.write(f'  Skipping {tool.name} - already on Cloudinary')
                
            except Exception as e:
                self.stdout.write(f'  ✗ Error processing {tool.name}: {str(e)}')
                tools_failed += 1
        
        # Migrate UserProfile avatars
        self.stdout.write('\\n=== Migrating User Avatars ===')
        avatars_migrated = 0
        avatars_failed = 0
        
        profiles_with_avatars = UserProfile.objects.exclude(avatar__isnull=True).exclude(avatar__exact='')
        self.stdout.write(f'Found {profiles_with_avatars.count()} user profiles with avatars')
        
        for profile in profiles_with_avatars:
            try:
                # Skip if already a Cloudinary URL and not forcing
                if 'cloudinary.com' in str(profile.avatar) and not force:
                    self.stdout.write(f'  Skipping {profile.user.username} - already on Cloudinary')
                    continue
                
                self.stdout.write(f'Processing: {profile.user.username}')
                
                if dry_run:
                    self.stdout.write(f'  Would migrate: {profile.avatar}')
                    avatars_migrated += 1
                    continue
                
                # Get the current avatar path/URL
                avatar_path = str(profile.avatar)
                
                # Handle local file paths
                if not avatar_path.startswith('http'):
                    # It's a local file
                    full_path = os.path.join(settings.MEDIA_ROOT, avatar_path)
                    if os.path.exists(full_path):
                        # Upload local file to Cloudinary
                        result = cloudinary.uploader.upload(
                            full_path,
                            folder='ai_tools_directory/avatars',
                            public_id=f'avatar_{profile.user.id}_{profile.user.username}',
                            overwrite=force,
                            transformation={
                                'width': 200,
                                'height': 200,
                                'crop': 'fill',
                                'gravity': 'face',
                                'quality': 'auto:good'
                            }
                        )
                        
                        # Update the model with Cloudinary URL
                        profile.avatar = result['public_id']
                        profile.save()
                        
                        self.stdout.write(f'  ✓ Migrated local file: {profile.user.username}')
                        avatars_migrated += 1
                    else:
                        self.stdout.write(f'  ⚠ Local file not found: {full_path}')
                        avatars_failed += 1
                else:
                    # It's already a URL
                    if 'cloudinary.com' not in avatar_path:
                        # External URL - download and upload to Cloudinary
                        try:
                            response = requests.get(avatar_path, timeout=10)
                            if response.status_code == 200:
                                result = cloudinary.uploader.upload(
                                    avatar_path,
                                    folder='ai_tools_directory/avatars',
                                    public_id=f'avatar_{profile.user.id}_{profile.user.username}',
                                    overwrite=force,
                                    transformation={
                                        'width': 200,
                                        'height': 200,
                                        'crop': 'fill',
                                        'gravity': 'face',
                                        'quality': 'auto:good'
                                    }
                                )
                                
                                # Update the model with Cloudinary public_id
                                profile.avatar = result['public_id']
                                profile.save()
                                
                                self.stdout.write(f'  ✓ Migrated external URL: {profile.user.username}')
                                avatars_migrated += 1
                            else:
                                self.stdout.write(f'  ⚠ Could not download: {avatar_path} (HTTP {response.status_code})')
                                avatars_failed += 1
                        except Exception as e:
                            self.stdout.write(f'  ✗ Error downloading {avatar_path}: {str(e)}')
                            avatars_failed += 1
                    else:
                        self.stdout.write(f'  Skipping {profile.user.username} - already on Cloudinary')
                
            except Exception as e:
                self.stdout.write(f'  ✗ Error processing {profile.user.username}: {str(e)}')
                avatars_failed += 1
        
        # Summary
        self.stdout.write('\\n=== Migration Summary ===')
        if dry_run:
            self.stdout.write('DRY RUN - No actual changes made')
        
        self.stdout.write(f'Tool logos:')
        self.stdout.write(f'  ✓ Successfully migrated: {tools_migrated}')
        self.stdout.write(f'  ✗ Failed: {tools_failed}')
        
        self.stdout.write(f'User avatars:')
        self.stdout.write(f'  ✓ Successfully migrated: {avatars_migrated}')
        self.stdout.write(f'  ✗ Failed: {avatars_failed}')
        
        total_migrated = tools_migrated + avatars_migrated
        total_failed = tools_failed + avatars_failed
        
        self.stdout.write(f'\\nTotal:')
        self.stdout.write(f'  ✓ Successfully migrated: {total_migrated}')
        self.stdout.write(f'  ✗ Failed: {total_failed}')
        
        if not dry_run and total_migrated > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\\nMigration completed! {total_migrated} images successfully moved to Cloudinary.'
                )
            )
        elif dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f'\\nDry run completed. {total_migrated} images would be migrated to Cloudinary.'
                )
            )
