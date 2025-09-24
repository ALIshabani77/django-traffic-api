from django.contrib import admin
from .models import Owner, Car, Road, TollStation, TrafficLog


admin.site.register(Owner)
admin.site.register(Car)
admin.site.register(Road)
admin.site.register(TollStation)
admin.site.register(TrafficLog)