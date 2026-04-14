from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Avg, Count, F, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, ProductForm, SupplierForm
from .models import Category, Product, Order, OrderDetail, Supplier


def _get_cart(session) -> dict:
	return session.setdefault("cart", {})


def _cart_items_and_total(session):
	cart = _get_cart(session)
	items = []
	total = Decimal("0.00")

	if not cart:
		return items, total

	products = Product.objects.filter(id__in=[int(pid) for pid in cart.keys()])
	product_map = {p.id: p for p in products}

	for product_id, quantity in cart.items():
		product = product_map.get(int(product_id))
		if not product:
			continue
		qty = int(quantity)
		subtotal = product.price * qty
		total += subtotal
		items.append(
			{
				"product": product,
				"quantity": qty,
				"subtotal": subtotal,
			}
		)

	return items, total


def shop(request: HttpRequest) -> HttpResponse:
	products = Product.objects.select_related("category", "supplier").all()
	categories = Category.objects.all()
	return render(request, "inventory/shop.html", {"products": products, "categories": categories})


def cart_add(request: HttpRequest, product_id: int) -> HttpResponse:
	product = get_object_or_404(Product, id=product_id)
	qty = max(1, int(request.POST.get("quantity", 1)))
	cart = _get_cart(request.session)
	key = str(product.id)
	cart[key] = min(product.stock_quantity, int(cart.get(key, 0)) + qty)
	request.session.modified = True
	return redirect("cart")


def cart_remove(request: HttpRequest, product_id: int) -> HttpResponse:
	cart = _get_cart(request.session)
	cart.pop(str(product_id), None)
	request.session.modified = True
	return redirect("cart")


def cart_view(request: HttpRequest) -> HttpResponse:
	items, total = _cart_items_and_total(request.session)
	return render(request, "inventory/cart.html", {"items": items, "total": total})


@transaction.atomic
def checkout(request: HttpRequest) -> HttpResponse:
	if request.method == "GET":
		items, total = _cart_items_and_total(request.session)
		return render(request, "inventory/checkout.html", {"items": items, "total": total})

	customer_name = request.POST.get("customer_name", "").strip()
	customer_email = request.POST.get("customer_email", "").strip()
	customer_phone = request.POST.get("customer_phone", "").strip()

	if not customer_name or not customer_email:
		items, total = _cart_items_and_total(request.session)
		return render(
			request,
			"inventory/checkout.html",
			{"items": items, "total": total, "error": "Name and email are required."},
		)

	items, total = _cart_items_and_total(request.session)
	if not items:
		return redirect("shop")

	for item in items:
		if item["quantity"] > item["product"].stock_quantity:
			return render(
				request,
				"inventory/checkout.html",
				{
					"items": items,
					"total": total,
					"error": f"Insufficient stock for {item['product'].name}.",
				},
			)

	order = Order.objects.create(
		customer_name=customer_name,
		customer_email=customer_email,
		customer_phone=customer_phone,
		total_amount=total,
		discount=Decimal("0.00"),
	)

	for item in items:
		OrderDetail.objects.create(
			order=order,
			product=item["product"],
			quantity=item["quantity"],
			unit_price=item["product"].price,
			subtotal=item["subtotal"],
		)

	request.session["cart"] = {}
	request.session.modified = True
	return redirect("checkout-success", order_id=order.id)


def checkout_success(request: HttpRequest, order_id: int) -> HttpResponse:
	order = get_object_or_404(Order, id=order_id)
	return render(request, "inventory/checkout_success.html", {"order": order})


def _admin_only(user) -> bool:
	return user.is_authenticated and (user.is_staff or user.is_superuser)


@login_required
def admin_dashboard(request: HttpRequest) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	totals = {
		"product_count": Product.objects.count(),
		"category_count": Category.objects.count(),
		"order_count": Order.objects.count(),
		"total_sales": Order.objects.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00"),
		"low_stock_count": Product.objects.filter(stock_quantity__lte=F("minimum_stock")).count(),
	}
	return render(request, "inventory/admin_dashboard.html", totals)


@login_required
def admin_reports(request: HttpRequest) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	monthly_sales = (
		Order.objects.values("order_date__year", "order_date__month")
		.annotate(total=Sum("total_amount"), count=Count("id"))
		.order_by("-order_date__year", "-order_date__month")
	)
	supplier_performance = (
		OrderDetail.objects.values("product__supplier__name")
		.annotate(
			total_sales=Sum("subtotal"),
			total_units=Sum("quantity"),
			avg_unit_price=Avg("unit_price"),
		)
		.order_by("-total_sales")
	)
	low_stock_products = Product.objects.filter(stock_quantity__lte=F("minimum_stock"))

	return render(
		request,
		"inventory/admin_reports.html",
		{
			"monthly_sales": monthly_sales,
			"supplier_performance": supplier_performance,
			"low_stock_products": low_stock_products,
		},
	)


@login_required
def admin_products(request: HttpRequest) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	if request.method == "POST":
		form = ProductForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, "Product added successfully.")
			return redirect("admin-products")
	else:
		form = ProductForm()

	products = Product.objects.select_related("category", "supplier").all()
	return render(
		request,
		"inventory/admin_products.html",
		{"form": form, "products": products, "editing": False},
	)


@login_required
def admin_product_edit(request: HttpRequest, product_id: int) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	product = get_object_or_404(Product, id=product_id)

	if request.method == "POST":
		form = ProductForm(request.POST, instance=product)
		if form.is_valid():
			form.save()
			messages.success(request, "Product updated successfully.")
			return redirect("admin-products")
	else:
		form = ProductForm(instance=product)

	products = Product.objects.select_related("category", "supplier").all()
	return render(
		request,
		"inventory/admin_products.html",
		{"form": form, "products": products, "editing": True, "editing_product": product},
	)


@login_required
def admin_categories(request: HttpRequest) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	if request.method == "POST":
		form = CategoryForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, "Category added successfully.")
			return redirect("admin-categories")
	else:
		form = CategoryForm()

	categories = Category.objects.all()
	return render(request, "inventory/admin_categories.html", {"form": form, "categories": categories})


@login_required
def admin_category_edit(request: HttpRequest, category_id: int) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	category = get_object_or_404(Category, id=category_id)

	if request.method == "POST":
		form = CategoryForm(request.POST, instance=category)
		if form.is_valid():
			form.save()
			messages.success(request, "Category updated successfully.")
			return redirect("admin-categories")
	else:
		form = CategoryForm(instance=category)

	categories = Category.objects.all()
	return render(
		request,
		"inventory/admin_categories.html",
		{"form": form, "categories": categories, "editing": True, "editing_item": category},
	)


@login_required
def admin_suppliers(request: HttpRequest) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	if request.method == "POST":
		form = SupplierForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, "Supplier added successfully.")
			return redirect("admin-suppliers")
	else:
		form = SupplierForm()

	suppliers = Supplier.objects.all()
	return render(request, "inventory/admin_suppliers.html", {"form": form, "suppliers": suppliers})


@login_required
def admin_supplier_edit(request: HttpRequest, supplier_id: int) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	supplier = get_object_or_404(Supplier, id=supplier_id)

	if request.method == "POST":
		form = SupplierForm(request.POST, instance=supplier)
		if form.is_valid():
			form.save()
			messages.success(request, "Supplier updated successfully.")
			return redirect("admin-suppliers")
	else:
		form = SupplierForm(instance=supplier)

	suppliers = Supplier.objects.all()
	return render(
		request,
		"inventory/admin_suppliers.html",
		{"form": form, "suppliers": suppliers, "editing": True, "editing_item": supplier},
	)


@login_required
def admin_product_delete(request: HttpRequest, product_id: int) -> HttpResponse:
	if not _admin_only(request.user):
		return redirect("login")

	product = get_object_or_404(Product, id=product_id)

	order_count = product.order_details.count()
	if order_count > 0:
		messages.error(
			request,
			f"Cannot delete {product.name}. It has {order_count} associated order(s).",
		)
		return redirect("admin-products")

	product_name = product.name
	product.delete()
	messages.success(request, f"Product '{product_name}' deleted successfully.")
	return redirect("admin-products")
