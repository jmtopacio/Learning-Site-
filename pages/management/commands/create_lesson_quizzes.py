from django.core.management.base import BaseCommand
from pages.models import Quiz, Question, Choice


class Command(BaseCommand):
    help = 'Create lesson-specific quizzes for the About page sections'

    def handle(self, *args, **options):
        # Quiz 1: Minasa Festival History
        quiz1 = Quiz.objects.create(
            title="Minasa Festival History Quiz",
            description="Test your knowledge about the history and origins of the Minasa Festival.",
            difficulty_level="beginner",
            time_limit=5,
            is_active=True
        )

        # Question 1.1
        q1_1 = Question.objects.create(
            quiz=quiz1,
            text="What does the name 'Minasa' mean in Tagalog?",
            question_type="multiple_choice",
            points=1,
            explanation="Minasa comes from the Tagalog root 'masa', which means 'to knead' or 'to mix', reflecting the hand-kneading process of the dough.",
            order=1
        )
        Choice.objects.create(question=q1_1, text="To bake", is_correct=False)
        Choice.objects.create(question=q1_1, text="To knead or mix", is_correct=True)
        Choice.objects.create(question=q1_1, text="To celebrate", is_correct=False)
        Choice.objects.create(question=q1_1, text="To dance", is_correct=False)

        # Question 1.2
        q1_2 = Question.objects.create(
            quiz=quiz1,
            text="When was the Minasa Festival officially launched?",
            question_type="multiple_choice",
            points=1,
            explanation="The Minasa Festival was officially launched in 2011 as part of Bustos's founding anniversary celebration.",
            order=2
        )
        Choice.objects.create(question=q1_2, text="2010", is_correct=False)
        Choice.objects.create(question=q1_2, text="2011", is_correct=True)
        Choice.objects.create(question=q1_2, text="2012", is_correct=False)
        Choice.objects.create(question=q1_2, text="2015", is_correct=False)

        # Question 1.3
        q1_3 = Question.objects.create(
            quiz=quiz1,
            text="During the Spanish colonial period, Minasa was originally made using leftover egg yolks from construction projects.",
            question_type="true_false",
            points=1,
            explanation="True! Wealthy families used egg whites in bahay na bato construction, and resourceful homemakers used the leftover yolks to make Minasa.",
            order=3
        )
        Choice.objects.create(question=q1_3, text="True", is_correct=True)
        Choice.objects.create(question=q1_3, text="False", is_correct=False)

        # Quiz 2: Minasa Cookies & Traditional Crafts
        quiz2 = Quiz.objects.create(
            title="Traditional Minasa Cookies Quiz",
            description="Learn about the traditional ingredients and making process of Minasa cookies.",
            difficulty_level="beginner",
            time_limit=5,
            is_active=True
        )

        # Question 2.1
        q2_1 = Question.objects.create(
            quiz=quiz2,
            text="Which of these is NOT mentioned as a traditional ingredient in Minasa cookies?",
            question_type="multiple_choice",
            points=1,
            explanation="Chocolate chips are not mentioned as a traditional ingredient. The cookies use organic flour, honey, spices, natural oils, and herbs.",
            order=1
        )
        Choice.objects.create(question=q2_1, text="Organic flour", is_correct=False)
        Choice.objects.create(question=q2_1, text="Honey from community beehives", is_correct=False)
        Choice.objects.create(question=q2_1, text="Chocolate chips", is_correct=True)
        Choice.objects.create(question=q2_1, text="Natural oils from local nuts", is_correct=False)

        # Question 2.2
        q2_2 = Question.objects.create(
            quiz=quiz2,
            text="The decorative patterns on Minasa cookies have cultural significance and tell stories.",
            question_type="true_false",
            points=1,
            explanation="True! Each design has cultural significance, from harvest symbols to family crests, connecting the present to ancestral past.",
            order=2
        )
        Choice.objects.create(question=q2_2, text="True", is_correct=True)
        Choice.objects.create(question=q2_2, text="False", is_correct=False)

        # Quiz 3: Festival Activities & Sustainability
        quiz3 = Quiz.objects.create(
            title="Festival Activities & Sustainability Quiz",
            description="Test your knowledge about festival activities and sustainable practices.",
            difficulty_level="intermediate",
            time_limit=7,
            is_active=True
        )

        # Question 3.1
        q3_1 = Question.objects.create(
            quiz=quiz3,
            text="Which activity allows visitors to learn traditional cookie making techniques?",
            question_type="multiple_choice",
            points=1,
            explanation="Cookie Making Workshops offer hands-on learning from master bakers, covering everything from ingredient selection to decorative techniques.",
            order=1
        )
        Choice.objects.create(question=q3_1, text="Cultural Performances", is_correct=False)
        Choice.objects.create(question=q3_1, text="Cookie Making Workshops", is_correct=True)
        Choice.objects.create(question=q3_1, text="Artisan Markets", is_correct=False)
        Choice.objects.create(question=q3_1, text="Community Feasts", is_correct=False)

        # Question 3.2
        q3_2 = Question.objects.create(
            quiz=quiz3,
            text="What type of tours showcase eco-friendly practices at the festival?",
            question_type="multiple_choice",
            points=2,
            explanation="Sustainability Tours explore eco-friendly practices through guided tours of organic farms, traditional gardens, and sustainable production facilities.",
            order=2
        )
        Choice.objects.create(question=q3_2, text="Cultural Tours", is_correct=False)
        Choice.objects.create(question=q3_2, text="Sustainability Tours", is_correct=True)
        Choice.objects.create(question=q3_2, text="Heritage Tours", is_correct=False)
        Choice.objects.create(question=q3_2, text="Adventure Tours", is_correct=False)

        self.stdout.write(
            self.style.SUCCESS('Successfully created lesson-specific quizzes!')
        )
        self.stdout.write(
            self.style.SUCCESS(f'Created "{quiz1.title}" with {quiz1.questions.count()} questions')
        )
        self.stdout.write(
            self.style.SUCCESS(f'Created "{quiz2.title}" with {quiz2.questions.count()} questions')
        )
        self.stdout.write(
            self.style.SUCCESS(f'Created "{quiz3.title}" with {quiz3.questions.count()} questions')
        )