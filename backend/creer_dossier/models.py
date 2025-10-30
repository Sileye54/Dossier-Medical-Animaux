from django.db import models

class Owner(models.Model):
    first_name = models.CharField(max_length=80)
    last_name  = models.CharField(max_length=80)
    phone      = models.CharField(max_length=40, blank=True)
    email      = models.EmailField(blank=True)

    def __str__(self):
        return f"{self.last_name}, {self.first_name}"

class Animal(models.Model):
    SPECIES = [("dog","Dog"),("cat","Cat"),("other","Other")]
    name       = models.CharField(max_length=120)
    species    = models.CharField(max_length=16, choices=SPECIES)
    birth_date = models.DateField(null=True, blank=True)
    owner      = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="animals")

    def __str__(self):
        return f"{self.name} ({self.species})"
