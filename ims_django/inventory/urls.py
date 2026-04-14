from django.urls import path

from . import views

urlpatterns = [
    path("", views.shop, name="shop"),
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart-add"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart-remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/success/<int:order_id>/", views.checkout_success, name="checkout-success"),
    path("admin-dashboard/", views.admin_dashboard, name="admin-dashboard"),
    path("admin-reports/", views.admin_reports, name="admin-reports"),
    path("admin-products/", views.admin_products, name="admin-products"),
    path("admin-products/<int:product_id>/edit/", views.admin_product_edit, name="admin-product-edit"),
    path("admin-products/<int:product_id>/delete/", views.admin_product_delete, name="admin-product-delete"),
    path("admin-categories/", views.admin_categories, name="admin-categories"),
    path("admin-categories/<int:category_id>/edit/", views.admin_category_edit, name="admin-category-edit"),
    path("admin-suppliers/", views.admin_suppliers, name="admin-suppliers"),
    path("admin-suppliers/<int:supplier_id>/edit/", views.admin_supplier_edit, name="admin-supplier-edit"),
]