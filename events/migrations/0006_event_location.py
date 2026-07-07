from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('events', '0005_galleryimage'),
    ]

    operations = [
        migrations.AddField(
            model_name='event',
            name='location',
            field=models.CharField(blank=True, help_text='City, venue, or country where the event took place', max_length=200),
        ),
    ]
