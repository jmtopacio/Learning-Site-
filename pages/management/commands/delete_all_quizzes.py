from django.core.management.base import BaseCommand
from pages.models import Quiz


class Command(BaseCommand):
    help = 'Delete all quizzes from the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--noinput',
            action='store_true',
            help='Skip confirmation prompt',
        )

    def handle(self, *args, **options):
        quiz_count = Quiz.objects.count()
        
        if quiz_count == 0:
            self.stdout.write(
                self.style.WARNING('No quizzes found in the database.')
            )
            return
        
        if not options['noinput']:
            self.stdout.write(
                self.style.WARNING(
                    f'This will delete {quiz_count} quiz(es) and all related data '
                    '(questions, choices, quiz attempts, and user answers).'
                )
            )
            confirm = input('Are you sure you want to continue? (yes/no): ')
            if confirm.lower() != 'yes':
                self.stdout.write(self.style.ERROR('Operation cancelled.'))
                return
        
        # Delete all quizzes (CASCADE will handle related objects)
        deleted_count, _ = Quiz.objects.all().delete()
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully deleted {quiz_count} quiz(es) and all related data.'
            )
        )

