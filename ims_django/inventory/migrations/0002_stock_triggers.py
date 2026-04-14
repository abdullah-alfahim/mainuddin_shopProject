from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            CREATE TRIGGER IF NOT EXISTS deduct_stock_after_orderdetail_insert
            AFTER INSERT ON inventory_orderdetail
            FOR EACH ROW
            BEGIN
                UPDATE inventory_product
                SET stock_quantity = stock_quantity - NEW.quantity
                WHERE id = NEW.product_id;
            END;

            CREATE TRIGGER IF NOT EXISTS prevent_negative_stock_before_orderdetail_insert
            BEFORE INSERT ON inventory_orderdetail
            FOR EACH ROW
            BEGIN
                SELECT CASE
                    WHEN (SELECT stock_quantity FROM inventory_product WHERE id = NEW.product_id) < NEW.quantity
                    THEN RAISE(ABORT, 'Insufficient stock for this product')
                END;
            END;
            """,
            reverse_sql="""
            DROP TRIGGER IF EXISTS deduct_stock_after_orderdetail_insert;
            DROP TRIGGER IF EXISTS prevent_negative_stock_before_orderdetail_insert;
            """,
        ),
    ]
