from django.db import migrations


def add_featured_videos(apps, schema_editor):
    Video = apps.get_model('pages', 'Video')
    featured_videos = [
        {
            'title': 'Minasa Festival Street Parade',
            'description': 'Street-level footage that captures the scale and color of the Minasa Festival parade.',
            'video_url': 'https://youtu.be/2o2KS10nTis?si=ajpcFARoIz6JcBWb',
            'category': 'Festival Highlights',
            'tags': 'festival, parade, community'
        },
        {
            'title': 'Cookie Crafting Workshop',
            'description': 'Demonstration of traditional Minasa cookie techniques shared by local bakers.',
            'video_url': 'https://youtu.be/JBRC4pr5bjo?si=jQY23qCWFEGh2Nf6',
            'category': 'Culinary',
            'tags': 'cookies, workshop, culinary'
        },
        {
            'title': 'Cultural Dance Showcase',
            'description': 'Cultural troupe performing signature Minasa choreography on the main stage.',
            'video_url': 'https://youtu.be/AEty07wt-3U?si=EOIiKR0_biy0-WqF',
            'category': 'Performances',
            'tags': 'dance, culture, performance'
        },
        {
            'title': 'Community Voices',
            'description': 'Short interviews with residents about what the festival means to them.',
            'video_url': 'https://youtu.be/iglELfdL6RI?si=gNWXs1YP8iVwPnqe',
            'category': 'Community',
            'tags': 'community, interviews, stories'
        },
    ]

    for video in featured_videos:
        Video.objects.get_or_create(
            video_url=video['video_url'],
            defaults={
                'title': video['title'],
                'description': video['description'],
                'category': video['category'],
                'tags': video['tags'],
                'is_active': True,
            }
        )


def remove_featured_videos(apps, schema_editor):
    Video = apps.get_model('pages', 'Video')
    video_urls = [
        'https://youtu.be/2o2KS10nTis?si=ajpcFARoIz6JcBWb',
        'https://youtu.be/JBRC4pr5bjo?si=jQY23qCWFEGh2Nf6',
        'https://youtu.be/AEty07wt-3U?si=EOIiKR0_biy0-WqF',
        'https://youtu.be/iglELfdL6RI?si=gNWXs1YP8iVwPnqe',
    ]
    Video.objects.filter(video_url__in=video_urls).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('pages', '0009_change_about_to_lessons'),
    ]

    operations = [
        migrations.RunPython(add_featured_videos, remove_featured_videos),
    ]


