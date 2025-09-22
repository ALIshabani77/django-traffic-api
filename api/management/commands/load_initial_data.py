import json
import os
import re
from django.core.management.base import BaseCommand
from django.conf import settings
from api.models import Owner, Car, Road, TollStation, TrafficLog
from django.db import transaction

class Command(BaseCommand):
    help = 'Loads all initial data from the 4 JSON files into the database'

    def handle(self, *args, **kwargs):
        with transaction.atomic():
            self.stdout.write('Deleting old data...')
            Owner.objects.all().delete()
            Road.objects.all().delete()
            TollStation.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Old data deleted.'))


            self.stdout.write("Loading owners and their cars...")
            owner_file = os.path.join(settings.BASE_DIR, 'data', 'owners.json')
            
            with open(owner_file, 'r', encoding='utf-8') as f:
                owners_and_cars_data = json.load(f)
                
                for owner_data in owners_and_cars_data:
                    new_owner, _ = Owner.objects.get_or_create(
                        national_id=owner_data['national_code'],
                        defaults={'name': owner_data['name'], 'age': owner_data['age']}
                    )
                    
                    if 'ownerCar' in owner_data:
                        for car_data in owner_data['ownerCar']:
                            car_type_value = car_data['type']
                            if car_type_value == 'small':
                                car_type_value = Car.CarType.LIGHT
                            elif car_type_value == 'big':
                                car_type_value = Car.CarType.HEAVY
                            
                            Car.objects.get_or_create(
                                plate_number=str(car_data['id']),
                                defaults={
                                    'owner': new_owner,
                                    'color': car_data['color'],
                                    'length': car_data['length'],
                                    'car_type': car_type_value,
                                    'loadable_weight': car_data.get('load_valume')
                                }
                            )
            self.stdout.write(self.style.SUCCESS(f'{Owner.objects.count()} owners and {Car.objects.count()} cars loaded.'))

            
            self.stdout.write("Loading roads...")
            road_file = os.path.join(settings.BASE_DIR, 'data', 'roads.json')
            with open(road_file, 'r', encoding='utf-8') as f:
                roads_data = json.load(f) 
                for item in roads_data:
                    if item.get('name'):
                        Road.objects.get_or_create(
                            name=item['name'],
                            defaults={'width': item['width'], 'geom': item['geom']}
                        )
            self.stdout.write(self.style.SUCCESS(f'{Road.objects.count()} roads loaded.'))


            self.stdout.write("Loading toll stations...")
            toll_file = os.path.join(settings.BASE_DIR, 'data', 'tollStations.json')
            with open(toll_file, 'r', encoding='utf-8') as f:
                tolls_data = json.load(f)
                for item in tolls_data:
                    match = re.search(r'POINT \((\S+) (\S+)\)', item['location'])
                    if match:
                        lon, lat = map(float, match.groups())
                        TollStation.objects.get_or_create(
                            name=item['name'],
                            defaults={
                                'toll_per_cross': item['toll_per_cross'],
                                'location_lat': lat,
                                'location_lon': lon
                            }
                        )
            self.stdout.write(self.style.SUCCESS(f'{TollStation.objects.count()} toll stations loaded.'))
            
            
            self.stdout.write("Loading traffic logs...")
            nodes_file = os.path.join(settings.BASE_DIR, 'data', 'all_nodes.json')
            with open(nodes_file, 'r', encoding='utf-8') as f:
                nodes_data = json.load(f)
            
            all_cars = {car.plate_number: car for car in Car.objects.all()}
            all_roads = list(Road.objects.all()) 
            road_count = len(all_roads)

            logs_to_create = []
            if road_count > 0:
                for i, item in enumerate(nodes_data):
                    car = all_cars.get(str(item['car']))
                    if car:
                        road = all_roads[i % road_count]
                        log = TrafficLog(
                            car=car,
                            road=road,
                            timestamp=item['date']
                        )
                        logs_to_create.append(log)
            
            TrafficLog.objects.bulk_create(logs_to_create)
            self.stdout.write(self.style.SUCCESS(f'{len(logs_to_create)} traffic logs created.'))

        self.stdout.write(self.style.SUCCESS('All initial data loaded successfully!'))