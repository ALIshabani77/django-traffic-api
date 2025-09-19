from django.db import models
from django.core.exceptions import ValidationError

class Owner(models.Model):
    name = models.CharField(max_length=100)
    national_id = models.CharField(max_length=10, unique=True, primary_key=True)
    age = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.name} ({self.national_id})"

class Car(models.Model):
    class CarType(models.TextChoices):
        LIGHT = 'light', 'سبک'
        HEAVY = 'heavy', 'سنگین'

    plate_number = models.CharField(max_length=20, unique=True, primary_key=True)
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name='cars')
    color = models.CharField(max_length=30)
    length = models.FloatField()
    car_type = models.CharField(max_length=5, choices=CarType.choices)
    loadable_weight = models.FloatField(null=True, blank=True, help_text="فقط برای خودروهای سنگین (به کیلوگرم)")

    def __str__(self):
        return self.plate_number
    
    def clean(self):

        if self.car_type == self.CarType.HEAVY:
            if Car.objects.filter(owner=self.owner, car_type=self.CarType.HEAVY).exclude(pk=self.pk).exists():
                raise ValidationError(f"مالک {self.owner.name} قبلاً یک خودروی سنگین دارد.")
        
        if self.car_type == self.CarType.LIGHT and self.loadable_weight is not None:
            raise ValidationError("خودروی سبک نمی‌تواند وزن قابل بارگیری داشته باشد.")
        if self.car_type == self.CarType.HEAVY and self.loadable_weight is None:
            raise ValidationError("خودروی سنگین باید وزن قابل بارگیری داشته باشد.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
class Road(models.Model):
    name = models.CharField(max_length=255)
    width = models.FloatField()
    geom = models.TextField()

    def __str__(self):
        return f"{self.name} (عرض: {self.width} متر)"

class TollStation(models.Model):
    name = models.CharField(max_length=100)
    toll_per_cross = models.PositiveIntegerField()
    location_lat = models.FloatField()
    location_lon = models.FloatField()

    def __str__(self):
        return self.name

class TrafficLog(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='traffic_logs')
    road = models.ForeignKey(Road, on_delete=models.CASCADE, related_name='traffic_logs')
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"تردد {self.car.plate_number} در جاده {self.road.name} در زمان {self.timestamp}"