

@app.route('/api/products', methods=['POST'])
def create_product():
   

    data = request.json

    # 1. Validate required input fields
    required_fields = ['name', 'sku', 'price', 'warehouse_id']
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    try:
        # 2. Enforce SKU uniqueness across the platform
        existing_product = Product.query.filter_by(sku=data['sku']).first()
        if existing_product:
            return jsonify({"error": "SKU already exists"}), 409

        # 3. Validate price using Decimal for accuracy
        try:
            price = Decimal(str(data['price']))
            if price <= 0:
                return jsonify({"error": "Price must be greater than zero"}), 400
        except (InvalidOperation, ValueError, TypeError):
            return jsonify({"error": "Invalid price format"}), 400

        # 4. Verify warehouse existence
        warehouse = Warehouse.query.get(data['warehouse_id'])
        if not warehouse:
            return jsonify({"error": "Warehouse not found"}), 404

        # 5. Begin atomic transaction
        db.session.begin()

        # Create product record
        product = Product(
            name=data['name'].strip(),
            sku=data['sku'].strip().upper(),
            price=price
        )

        db.session.add(product)
        db.session.flush()  # Get product.id without committing

        # 6. Create inventory record
\        initial_quantity = max(data.get('initial_quantity', 0), 0)

        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=initial_quantity
        )

        db.session.add(inventory)

        # 7. Commit product and inventory together
        db.session.commit()

        return jsonify({
            "message": "Product created successfully",
            "product_id": product.id
        }), 201

    except IntegrityError:
        # Rollback in case of database constraint failure
        db.session.rollback()
        return jsonify({"error": "Database integrity error"}), 400

    except Exception as e:
        # Rollback on any unexpected error
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500
