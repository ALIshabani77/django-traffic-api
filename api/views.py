from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Car
from .serializers import CarSerializer

class CarListViewByColor(APIView):
    def get(self, request, color):

        color_map = {
            'red': 'red',
            'blue': 'blue',
            'قرمز': 'red',
            'آبی': 'blue'
        }
        english_color = color_map.get(color.lower())

        if not english_color:
            return Response({"error": "رنگ نامعتبر است. فقط قرمز و آبی پشتیبانی می‌شود."}, status=400)

        cars = Car.objects.filter(color__iexact=english_color)
        serializer = CarSerializer(cars, many=True)
        return Response(serializer.data)
    


class HeavyVehiclesOnNarrowRoadsView(APIView):
    def get(self, request):
        
        heavy_cars = Car.objects.filter(
            car_type=Car.CarType.HEAVY,
            traffic_logs__road__width__lt=20
        ).distinct()

        serializer = CarSerializer(heavy_cars, many=True)
        return Response(serializer.data)