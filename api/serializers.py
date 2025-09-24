from rest_framework import serializers
from .models import Car, Owner

class OwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Owner
        fields = [ 'name', 'national_id', 'age']


class CarSerializer(serializers.ModelSerializer):

    owner_name = serializers.CharField(source='owner.name', read_only=True)

    class Meta:
        model = Car
        fields = [
            'plate_number', 'color', 'length', 
            'car_type', 'loadable_weight', 
            'owner',    
            'owner_name'  
        ]
        
        extra_kwargs = {
            'owner': {'write_only': True}
        }