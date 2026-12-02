from pathlib import Path
from django.core.management.base import BaseCommand
from rentals.models import Car

class Command(BaseCommand):
    help = "Create or refresh the sample Drivewell fleet using the supplied local photographs."
    def handle(self, *args, **options):
        root = Path("cars")
        samples = [
            ("BMW", "5 Series 530i", "530i", "MH02DW5011", "Petrol", "Automatic", 5, 8200, "Mumbai", "A composed executive sedan with a refined cabin and confident highway manners.", "bmw-5-series.jpeg"),
            ("Mahindra", "Thar LX 4WD", "LX 4WD", "MH02DW5012", "Diesel", "Manual", 4, 5600, "Mumbai", "A rugged, open-road SUV ready for weekend escapes and mountain routes.", "mahindra-thar.webp"),
            ("Audi", "R8 V10", "V10", "MH02DW5013", "Petrol", "Automatic", 2, 18500, "Mumbai", "A striking performance coupe for a memorable drive.", "audi-r8.jpg"),
            ("Mercedes-Benz", "C-Class C 300", "C 300", "MH02DW5014", "Petrol", "Automatic", 5, 9800, "Mumbai", "A premium sedan with a calm ride and considered interior.", "bmw-5-series.jpeg"),
            ("Toyota", "Innova Crysta", "ZX", "MH02DW5015", "Diesel", "Automatic", 7, 6100, "Pune", "A spacious, comfortable choice for family travel and longer journeys.", "mahindra-scorpio.jpg"),
            ("Hyundai", "Creta SX", "SX Turbo", "MH02DW5016", "Petrol", "Automatic", 5, 3900, "Mumbai", "A versatile city SUV with an easygoing ride and room for five.", "car-front.avif"),
            ("Kia", "Seltos GTX", "GTX+", "MH02DW5017", "Petrol", "Automatic", 5, 4200, "Bengaluru", "A polished crossover for everyday commutes and out-of-town plans.", "car-color.avif"),
            ("Tata", "Safari Accomplished", "Accomplished+", "MH02DW5018", "Diesel", "Automatic", 7, 5900, "Pune", "A confident three-row SUV with generous room for passengers and luggage.", "mahindra-scorpio.jpg"),
        ]
        for i, item in enumerate(samples):
            brand, name, model, reg, fuel, trans, seats, rate, location, description, filename = item
            car, created = Car.objects.update_or_create(registration_number=reg, defaults={"brand":brand,"name":name,"model":model,"fuel_type":fuel,"transmission":trans,"seats":seats,"price_per_day":rate,"location":location,"description":description,"available":True,"featured":i < 3})
            if not car.image: car.image = str(root / filename); car.save(update_fields=["image"])
            self.stdout.write(f"{'Created' if created else 'Updated'} {brand} {name}")
