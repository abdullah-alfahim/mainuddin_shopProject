from django.db import models


class Category(models.Model):
	name = models.CharField(max_length=100, unique=True)

	class Meta:
		ordering = ["name"]

	def __str__(self) -> str:
		return self.name


class Supplier(models.Model):
	name = models.CharField(max_length=120)
	contact_number = models.CharField(max_length=20, blank=True)
	email = models.EmailField(blank=True)
	address = models.CharField(max_length=200, blank=True)

	class Meta:
		ordering = ["name"]

	def __str__(self) -> str:
		return self.name


class Product(models.Model):
	name = models.CharField(max_length=120)
	category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
	supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="products")
	price = models.DecimalField(max_digits=10, decimal_places=2)
	stock_quantity = models.PositiveIntegerField(default=0)
	minimum_stock = models.PositiveIntegerField(default=5)
	barcode = models.CharField(max_length=50, unique=True)
	expiry_date = models.DateField(null=True, blank=True)

	class Meta:
		ordering = ["name"]

	def __str__(self) -> str:
		return self.name


class Order(models.Model):
	customer_name = models.CharField(max_length=120)
	customer_email = models.EmailField()
	customer_phone = models.CharField(max_length=20, blank=True)
	order_date = models.DateField(auto_now_add=True)
	total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
	discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

	class Meta:
		ordering = ["-order_date", "-id"]

	def __str__(self) -> str:
		return f"Order #{self.id}"


class OrderDetail(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="details")
	product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_details")
	quantity = models.PositiveIntegerField()
	unit_price = models.DecimalField(max_digits=10, decimal_places=2)
	subtotal = models.DecimalField(max_digits=12, decimal_places=2)

	class Meta:
		ordering = ["id"]
