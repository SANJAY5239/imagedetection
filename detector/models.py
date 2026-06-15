from django.db import models



class Detection(models.Model):
    image = models.ImageField(upload_to="uploads/")
    result_image = models.ImageField(upload_to="results/", null=True, blank=True)
    detected_objects = models.TextField()
    total_objects = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
