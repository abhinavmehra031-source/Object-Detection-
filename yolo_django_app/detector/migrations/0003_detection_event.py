from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('detector', '0002_detection_labels'),
    ]

    operations = [
        migrations.AddField(
            model_name='detection',
            name='model_used',
            field=models.CharField(default='yolov8m', max_length=50),
        ),
        migrations.AddField(
            model_name='detection',
            name='conf_threshold',
            field=models.FloatField(default=0.4),
        ),
        migrations.AddField(
            model_name='detection',
            name='source_type',
            field=models.CharField(default='upload', max_length=20),
        ),
        migrations.CreateModel(
            name='DetectionEvent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('class_name', models.CharField(max_length=100)),
                ('confidence', models.FloatField()),
                ('x1', models.FloatField()),
                ('y1', models.FloatField()),
                ('x2', models.FloatField()),
                ('y2', models.FloatField()),
                ('frame_number', models.IntegerField(default=0)),
                ('detection', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='events',
                    to='detector.detection'
                )),
            ],
        ),
    ]
