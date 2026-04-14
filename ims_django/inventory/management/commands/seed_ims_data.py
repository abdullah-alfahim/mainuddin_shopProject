from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from inventory.models import Category, Supplier, Product


class Command(BaseCommand):
    help = "Seed initial data and create admin account for IMS project"

    def handle(self, *args, **options):
        electronics, _ = Category.objects.get_or_create(name="Electronics")
        stationery, _ = Category.objects.get_or_create(name="Stationery")
        grocery, _ = Category.objects.get_or_create(name="Grocery")

        tech_supplier, _ = Supplier.objects.get_or_create(
            name="Tech Supplies Ltd",
            defaults={"contact_number": "+8801700000001", "email": "tech@example.com"},
        )
        office_supplier, _ = Supplier.objects.get_or_create(
            name="Office Partner",
            defaults={"contact_number": "+8801700000002", "email": "office@example.com"},
        )
        food_supplier, _ = Supplier.objects.get_or_create(
            name="Daily Foods",
            defaults={"contact_number": "+8801700000003", "email": "foods@example.com"},
        )

        Product.objects.get_or_create(
            barcode="EL-001",
            defaults={
                "name": "Laptop",
                "category": electronics,
                "supplier": tech_supplier,
                "price": Decimal("75000.00"),
                "stock_quantity": 12,
                "minimum_stock": 3,
            },
        )
        Product.objects.get_or_create(
            barcode="EL-002",
            defaults={
                "name": "Wireless Mouse",
                "category": electronics,
                "supplier": tech_supplier,
                "price": Decimal("1200.00"),
                "stock_quantity": 20,
                "minimum_stock": 5,
            },
        )
        Product.objects.get_or_create(
            barcode="ST-001",
            defaults={
                "name": "Notebook",
                "category": stationery,
                "supplier": office_supplier,
                "price": Decimal("90.00"),
                "stock_quantity": 150,
                "minimum_stock": 30,
            },
        )
        Product.objects.get_or_create(
            barcode="GR-001",
            defaults={
                "name": "Coffee Jar",
                "category": grocery,
                "supplier": food_supplier,
                "price": Decimal("420.00"),
                "stock_quantity": 40,
                "minimum_stock": 10,
            },
        )

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write(self.style.SUCCESS("Created admin user (admin / admin123)"))
        else:
            self.stdout.write("Admin user already exists")

        self.stdout.write(self.style.SUCCESS("IMS seed data loaded successfully"))
