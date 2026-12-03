from django.db import models


class TimeStampedModel(models.Model): 
    """Abstract base: adds created_at and updated_at to any model that extends it."""

    created_at = models.DateTimeField(auto_now_add=True) # created initial time 
    updated_at = models.DateTimeField(auto_now=True) # creat updated time 

    class Meta: # class mentioned as abstract
        abstract = True