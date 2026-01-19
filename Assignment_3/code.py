
app = Flask(__name__)

# Assumptions 
# - Product table has a low_stock_threshold column (int)
# - InventoryHistory table logs sales as negative quantity_change
# - Recent sales = last 30 days
# - SupplierProducts links product, company, supplier
# - We only get the first supplier for each product

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
    try:
        # Step 1: Get all warehouses for this company
        warehouses = Warehouse.query.filter_by(company_id=company_id).all()
        if len(warehouses) == 0:
            return jsonify({"alerts": [], "total_alerts": 0})

        warehouse_ids = []
        for w in warehouses:
            warehouse_ids.append(w.id)

        alerts = []

        # Step 2: Check all inventory in these warehouses
        inventory_list = Inventory.query.filter(Inventory.warehouse_id.in_(warehouse_ids)).all()

        for inventory in inventory_list:
            product = Product.query.get(inventory.product_id)
            warehouse = Warehouse.query.get(inventory.warehouse_id)

            # Step 3: Use threshold from product or default 10
            if hasattr(product, 'low_stock_threshold'):
                threshold = product.low_stock_threshold
            else:
                threshold = 10

            # Step 4: Check if there are sales in last 30 days
            date_30_days_ago = datetime.now() - timedelta(days=30)
            recent_sales = InventoryHistory.query.filter(
                InventoryHistory.inventory_id == inventory.id,
                InventoryHistory.change_type == 'sale',
                InventoryHistory.created_at >= date_30_days_ago
            ).all()

            if len(recent_sales) == 0:
                continue  # skip if no recent sales

            # Step 5: Only alert if current stock < threshold
            if inventory.quantity < threshold:
                # calculate average daily sales
                total_sold = 0
                for sale in recent_sales:
                    total_sold += -sale.quantity_change  # sales are negative

                days = 30
                if total_sold > 0:
                    avg_daily_sales = total_sold / days
                else:
                    avg_daily_sales = 1  # avoid division by zero

                days_until_stockout = inventory.quantity / avg_daily_sales

                # Step 6: Get supplier info (first supplier)
                supplier_product = SupplierProducts.query.filter_by(
                    product_id=product.id, company_id=company_id
                ).first()

                supplier_info = None
                if supplier_product:
                    supplier = Suppliers.query.get(supplier_product.supplier_id)
                    if supplier:
                        supplier_info = {
                            "id": supplier.id,
                            "name": supplier.name,
                            "contact_email": supplier.contact_email
                        }

                alert = {
                    "product_id": product.id,
                    "product_name": product.name,
                    "sku": product.sku,
                    "warehouse_id": warehouse.id,
                    "warehouse_name": warehouse.name,
                    "current_stock": inventory.quantity,
                    "threshold": threshold,
                    "days_until_stockout": days_until_stockout,
                    "supplier": supplier_info
                }
                alerts.append(alert)

        return jsonify({"alerts": alerts, "total_alerts": len(alerts)})

    except:
        return jsonify({"error": "Something went wrong"}), 500
