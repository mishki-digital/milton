import milton.fields
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('milton', '0002_pagecontentmodel'),
    ]

    operations = [
        migrations.RenameModel(
            old_name='Picture',
            new_name='ResponsiveImage',
        ),
        migrations.RenameModel(
            old_name='PictureOverlay',
            new_name='ResponsiveImageOverlay',
        ),
        migrations.RenameField(
            model_name='responsiveimage',
            old_name='picture_type',
            new_name='responsive_image_type',
        ),
        migrations.AlterModelOptions(
            name='responsiveimage',
            options={'verbose_name': 'Responsive image', 'verbose_name_plural': 'Responsive images'},
        ),
        migrations.AlterModelOptions(
            name='responsiveimageoverlay',
            options={'verbose_name': 'Responsive image overlay', 'verbose_name_plural': 'Responsive image overlays'},
        ),
        migrations.AlterField(
            model_name='responsiveimage',
            name='responsive_image_type',
            field=milton.fields.SettingChoicesField(blank=True, default='', help_text='Determines the template used for this image.', max_length=100, setting='MILTON_RESPONSIVE_IMAGE_TYPES', verbose_name='Type'),
        ),
        migrations.AlterField(
            model_name='responsiveimageoverlay',
            name='placement',
            field=models.CharField(choices=[('top-left', 'Top left'), ('top-center', 'Top center'), ('top-right', 'Top right'), ('center-left', 'Center left'), ('center', 'Center'), ('center-right', 'Center right'), ('bottom-left', 'Bottom left'), ('bottom-center', 'Bottom center'), ('bottom-right', 'Bottom right')], default='center', help_text='Where the content sits on the image.', max_length=16, verbose_name='Position'),
        ),
        migrations.AlterField(
            model_name='responsiveimageoverlay',
            name='theme',
            field=milton.fields.SettingChoicesField(blank=True, default='', help_text='Visual theme applied to this overlay.', include_blank=True, max_length=100, setting='MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES', verbose_name='Theme'),
        ),
    ]
