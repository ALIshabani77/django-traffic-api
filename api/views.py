from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Owner,Car,TrafficLog,TollStation
from .serializers import CarSerializer,OwnerSerializer,TollStationSerializer
from .utils import haversine
import re
from datetime import  timedelta
from django.utils.dateparse import parse_datetime
from rest_framework import generics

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
    

class TollCalculationView(APIView):
    def get(self, request):
        car_id = request.query_params.get('car_id')
        start_date_str = request.query_params.get('start_date')
        end_date_str = request.query_params.get('end_date')

        if not all([car_id, start_date_str, end_date_str]):
            return Response({"error": "پارامترهای car_id, start_date و end_date الزامی هستند."}, status=400)

        try:
            car = Car.objects.get(plate_number=str(car_id))
            start_date = parse_datetime(start_date_str + "T00:00:00Z")
            end_date = parse_datetime(end_date_str + "T23:59:59Z")
        except Car.DoesNotExist:
            return Response({"error": f"خودرو با شناسه {car_id} یافت نشد."}, status=404)
        except (ValueError, TypeError):
            return Response({"error": "فرمت تاریخ نامعتبر است. از فرمت YYYY-MM-DD استفاده کنید."}, status=400)

        traffic_logs = TrafficLog.objects.filter(
            car=car,
            timestamp__range=(start_date, end_date)
        ).select_related('road').order_by('timestamp')

        toll_stations = TollStation.objects.all()

        total_toll = 0
        passed_stations = {} 

        for log in traffic_logs:
            match = re.search(r'(\d+\.\d+)\s(\d+\.\d+)', log.road.geom)
            
            if not match:
                continue
            
            log_lon, log_lat = map(float, match.groups())
            
            for station in toll_stations:
                distance = haversine(log_lat, log_lon, station.location_lat, station.location_lon)
                
                if distance < 500:
                    last_pass_time = passed_stations.get(station.id)
                    
                    if not last_pass_time or (log.timestamp - last_pass_time) > timedelta(hours=1):
                        total_toll += station.toll_per_cross
                        
                        if car.car_type == Car.CarType.HEAVY and car.loadable_weight:
                            weight_toll = car.loadable_weight * 300
                            total_toll += weight_toll
                        
                        passed_stations[station.id] = log.timestamp
                        break 

        response_data = {
            'owner_name': car.owner.name,
            'plate_number': car.plate_number,
            'total_toll_paid': total_toll,
            'start_date': start_date_str,
            'end_date': end_date_str,
        }
        return Response(response_data)
    
    

class OwnerListCreateView(generics.ListCreateAPIView):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer

class CarListCreateView(generics.ListCreateAPIView):
    queryset = Car.objects.all()
    serializer_class = CarSerializer



class CarsByOwnerAgeView(generics.ListAPIView):
    
    serializer_class = CarSerializer 

    def get_queryset(self):
        
        return Car.objects.filter(owner__age__gt=70)


class LightCarsNearTollStation1View(APIView):
    def get(self, request):
        try:

            target_station = TollStation.objects.get(name="عوراضی 1")

        except TollStation.DoesNotExist:
            
            return Response({"error": "ایستگاه 'عوراضی 1' یافت نشد."}, status=404)
        
    
        light_cars = Car.objects.filter(car_type=Car.CarType.LIGHT)
        
        nearby_cars = [] 

        for car in light_cars:

            last_log = car.traffic_logs.order_by('-timestamp').first()
            
            if not last_log:

                continue 

            match = re.search(r'(\d+\.\d+)\s(\d+\.\d+)', last_log.road.geom)
            if not match:
                continue

            log_lon, log_lat = map(float, match.groups())

            distance = haversine(
                log_lat, log_lon, 
                target_station.location_lat, target_station.location_lon
            )

            if distance < 600:
                nearby_cars.append(car)

        serializer = CarSerializer(nearby_cars, many=True)
        return Response(serializer.data)



class OwnersByViolationView(APIView):
    def get(self, request):
       
        all_owners = Owner.objects.all()
        toll_stations = TollStation.objects.all()
        
        owner_tolls = [] 

        for owner in all_owners:
            total_toll_for_owner = 0
            
            for car in owner.cars.all():
                traffic_logs = car.traffic_logs.select_related('road').order_by('timestamp')
                passed_stations = {} 

                for log in traffic_logs:
                    match = re.search(r'(\d+\.\d+)\s(\d+\.\d+)', log.road.geom)
                    if not match:
                        continue
                    log_lon, log_lat = map(float, match.groups())
                    
                    for station in toll_stations:
                        distance = haversine(log_lat, log_lon, station.location_lat, station.location_lon)
                        
                        if distance < 500:
                            last_pass_time = passed_stations.get(station.id)
                            
                            if not last_pass_time or (log.timestamp - last_pass_time) > timedelta(hours=1):
                                total_toll_for_owner += station.toll_per_cross
                                if car.car_type == Car.CarType.HEAVY and car.loadable_weight:
                                    weight_toll = car.loadable_weight * 300
                                    total_toll_for_owner += weight_toll
                                
                                passed_stations[station.id] = log.timestamp
                                break
            
            if total_toll_for_owner > 0:
                owner_tolls.append({
                    'owner_info': owner,
                    'total_toll': total_toll_for_owner
                })

        sorted_owners = sorted(owner_tolls, key=lambda x: x['total_toll'], reverse=True)
        
        response_data = []
        for item in sorted_owners:
            response_data.append({
                'name': item['owner_info'].name,
                'national_id': item['owner_info'].national_id,
                'total_violation_amount': item['total_toll'] 
            })

        return Response(response_data)
    
class TollStationListView(generics.ListAPIView):
    queryset = TollStation.objects.all()
    serializer_class = TollStationSerializer