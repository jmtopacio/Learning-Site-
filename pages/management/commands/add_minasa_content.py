from django.core.management.base import BaseCommand
from pages.models import Content, Quiz


class Command(BaseCommand):
    help = 'Add Minasa Festival content with images'

    def handle(self, *args, **options):
        # Content 1: About Minasa Festival
        content1, created1 = Content.objects.get_or_create(
            title="About Minasa Festival",
            defaults={
                'body': '''
<p>The Minasa Festival is a vibrant celebration held in Bustos, Bulacan, Philippines, honoring the traditional Minasa cookie—a sweet, golden delicacy that has become a symbol of the town's rich cultural heritage.</p>

<div style="text-align: center; margin: 20px 0;">
    <img src="/static/images/minasa header.jpg" alt="Minasa Festival Header" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
</div>

<p>The festival showcases the artistry and craftsmanship of local bakers who have preserved the traditional recipe passed down through generations. Minasa cookies are known for their intricate designs, golden color, and delightful taste that combines the richness of egg yolks with the sweetness of sugar.</p>

<p>This annual celebration brings together the community to celebrate their shared heritage, promote local tourism, and preserve the traditional methods of making these beloved cookies. The festival features various activities including cookie-making demonstrations, cultural performances, and competitions.</p>
                ''',
                'section': 'lessons',
                'order': 1
            }
        )

        # Content 2: History and Origins
        content2, created2 = Content.objects.get_or_create(
            title="History and Origins of Minasa",
            defaults={
                'body': '''
<p>The history of Minasa cookies dates back to the Spanish colonial period in the Philippines. The name "Minasa" comes from the Tagalog root word "masa," which means "to knead" or "to mix," reflecting the traditional hand-kneading process used in making these cookies.</p>

<div style="text-align: center; margin: 20px 0;">
    <img src="/static/images/Minasa from Bulacan.avif" alt="Minasa from Bulacan" style="max-width: 100%; height: auto; border-radius: 8px;">
</div>

<p>Originally, Minasa cookies were made using leftover egg yolks from construction projects during the Spanish era. Wealthy families used egg whites in the construction of "bahay na bato" (stone houses), and resourceful homemakers found a creative way to use the leftover yolks by creating these delicious cookies.</p>

<p>Over time, the recipe evolved and became a treasured family secret passed down from generation to generation. Today, Minasa cookies are not just a treat but a symbol of Filipino ingenuity, resourcefulness, and the preservation of cultural traditions.</p>

<p>The Minasa Festival was officially launched in 2011 as part of Bustos's founding anniversary celebration, bringing this traditional delicacy into the spotlight and celebrating the artisans who keep this craft alive.</p>
                ''',
                'section': 'lessons',
                'order': 2
            }
        )

        # Content 3: Traditional Cookie Making
        content3, created3 = Content.objects.get_or_create(
            title="Traditional Minasa Cookie Making",
            defaults={
                'body': '''
<p>The traditional process of making Minasa cookies is an art form that requires skill, patience, and attention to detail. Each cookie is carefully crafted by hand, following methods that have been perfected over centuries.</p>

<div style="text-align: center; margin: 20px 0;">
    <img src="/static/images/Minasa.avif" alt="Traditional Minasa Cookies" style="max-width: 100%; height: auto; border-radius: 8px;">
</div>

<p><strong>Key Ingredients:</strong></p>
<ul>
    <li>Organic flour sourced from local mills</li>
    <li>Fresh egg yolks (the signature ingredient)</li>
    <li>Honey from community beehives</li>
    <li>Natural oils from local nuts</li>
    <li>Traditional spices and herbs</li>
</ul>

<p>The dough is hand-kneaded to achieve the perfect texture, then pressed into decorative molds that create intricate patterns. Each design has cultural significance, from harvest symbols to family crests, connecting the present to the ancestral past.</p>

<p>The cookies are then baked to a golden perfection, resulting in a crispy exterior with a rich, buttery flavor. The decorative patterns not only make the cookies visually appealing but also tell stories of the community's history and values.</p>
                ''',
                'section': 'lessons',
                'order': 3
            }
        )

        # Content 4: Festival Activities
        content4, created4 = Content.objects.get_or_create(
            title="Festival Activities and Events",
            defaults={
                'body': '''
<p>The Minasa Festival offers a variety of activities that celebrate the culture, traditions, and community spirit of Bustos, Bulacan. Visitors can immerse themselves in the rich heritage through hands-on experiences and cultural showcases.</p>

<div style="text-align: center; margin: 20px 0;">
    <img src="/static/images/minasa-festival-dance.jpg" alt="Minasa Festival Dance" style="max-width: 100%; height: auto; border-radius: 8px;">
</div>

<p><strong>Cookie Making Workshops:</strong> Learn the traditional techniques from master bakers. These workshops offer hands-on experience in kneading dough, using decorative molds, and understanding the cultural significance of each pattern.</p>

<p><strong>Cultural Performances:</strong> Enjoy traditional dances, music, and theatrical presentations that tell the story of Minasa and the community's heritage. These performances showcase the artistic talents of local performers.</p>

<p><strong>Artisan Markets:</strong> Browse and purchase authentic Minasa cookies, local crafts, and traditional products. Support local artisans and take home a piece of Bustos's cultural heritage.</p>

<p><strong>Sustainability Tours:</strong> Explore eco-friendly practices through guided tours of organic farms, traditional gardens, and sustainable production facilities. Learn about the community's commitment to environmental preservation.</p>

<p><strong>Community Feasts:</strong> Participate in communal meals featuring traditional Filipino dishes and, of course, Minasa cookies. Experience the warmth and hospitality of the Bustos community.</p>
                ''',
                'section': 'lessons',
                'order': 4
            }
        )

        # Create quizzes for content items that don't have one
        contents = [content1, content2, content3, content4]
        quiz_results = []
        
        for content in contents:
            if not content.quizzes.exists():
                Quiz.objects.create(
                    title=f"{content.title} Quiz",
                    description=f"Test your knowledge about {content.title}.",
                    content=content,
                    difficulty_level='beginner',
                    time_limit=10,
                    is_active=True
                )
                quiz_results.append(f'Created quiz for: "{content.title}"')
            else:
                quiz_results.append(f'Quiz already exists for: "{content.title}"')

        # Report results
        results = []
        if created1:
            results.append(f'Created: "{content1.title}"')
        else:
            results.append(f'Already exists: "{content1.title}"')
            
        if created2:
            results.append(f'Created: "{content2.title}"')
        else:
            results.append(f'Already exists: "{content2.title}"')
            
        if created3:
            results.append(f'Created: "{content3.title}"')
        else:
            results.append(f'Already exists: "{content3.title}"')
            
        if created4:
            results.append(f'Created: "{content4.title}"')
        else:
            results.append(f'Already exists: "{content4.title}"')

        self.stdout.write(
            self.style.SUCCESS('Minasa Festival content has been added!')
        )
        for result in results:
            self.stdout.write(self.style.SUCCESS(f'  - {result}'))
        
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Quiz creation status:'))
        for quiz_result in quiz_results:
            self.stdout.write(self.style.SUCCESS(f'  - {quiz_result}'))

