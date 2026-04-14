from django.contrib import admin

from .models import Category, Supplier, Product, Order, OrderDetail


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
	list_display = ("id", "name")
	search_fields = ("name",)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
	list_display = ("id", "name", "contact_number", "email")
	search_fields = ("name", "contact_number", "email")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
	list_display = ("id", "name", "category", "supplier", "price", "stock_quantity", "minimum_stock")
	list_filter = ("category", "supplier")
	search_fields = ("name", "barcode")


class OrderDetailInline(admin.TabularInline):
	model = OrderDetail
	extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
	list_display = ("id", "customer_name", "customer_email", "order_date", "total_amount")
	list_filter = ("order_date",)
	search_fields = ("customer_name", "customer_email")
	inlines = [OrderDetailInline]

# Register your models here.
