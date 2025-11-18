from .models import Content


def lessons_menu(request):
    """
    Context processor to make lesson titles available in all templates
    for the navigation dropdown menu.
    """
    lessons = Content.objects.filter(section='lessons').order_by('order', '-date_created')
    return {
        'lessons_menu': lessons
    }

