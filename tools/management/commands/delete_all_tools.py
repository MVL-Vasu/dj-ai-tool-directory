from django.core.management.base import BaseCommand
from tools.models import Tool, Category, Review
from django.db import transaction


class Command(BaseCommand):
    help = 'Delete all tools data from the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Confirm that you want to delete all tools data',
        )

    def handle(self, *args, **options):
        if not options['confirm']:
            self.stdout.write(
                self.style.WARNING(
                    'This command will delete ALL tools, reviews, and categories from the database.\n'
                    'This action is irreversible!\n\n'
                    'To confirm, run: python manage.py delete_all_tools --confirm'
                )
            )
            return

        self.stdout.write('Starting deletion of all tools data...')
        
        with transaction.atomic():
            # Count items before deletion
            tool_count = Tool.objects.count()
            review_count = Review.objects.count()
            category_count = Category.objects.count()
            
            # Delete in correct order to avoid foreign key constraints
            self.stdout.write('Deleting reviews...')
            Review.objects.all().delete()
            
            self.stdout.write('Deleting tools...')
            Tool.objects.all().delete()
            
            self.stdout.write('Deleting categories...')
            Category.objects.all().delete()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully deleted:\n'
                    f'- {tool_count} tools\n'
                    f'- {review_count} reviews\n'
                    f'- {category_count} categories\n'
                    f'Database is now clean!'
                )
            )
