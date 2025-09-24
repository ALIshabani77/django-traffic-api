from rest_framework import serializers
from .models import Car,Owner
class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = ['plate_number', 'color', 'length', 'car_type']




class OwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Owner
        fields = [ 'name', 'national_id', 'age']
        