from rest_framework import serializers
from .models import Owner, Animal

class OwnerInSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Owner
        fields = ["first_name", "last_name", "phone", "email"]

class AnimalInSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Animal
        fields = ["name", "species", "birth_date"]

class DossierCreateSerializer(serializers.Serializer):
    owner  = OwnerInSerializer()
    animal = AnimalInSerializer()

    def create(self, validated_data):
        owner_data  = validated_data["owner"]
        animal_data = validated_data["animal"]
        owner  = Owner.objects.create(**owner_data)
        animal = Animal.objects.create(owner=owner, **animal_data)
        return {"owner_id": owner.id, "animal_id": animal.id}
