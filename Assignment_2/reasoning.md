## Database Schema Reasoning

### Purpose
The purpose of this schema is to model a **complete inventory management system** that supports:

- Multiple companies, each with multiple warehouses
- Products stored in multiple warehouses with different quantities
- Tracking changes in inventory over time
- Supplier relationships and product sourcing
- Bundles of products
- Data integrity and auditing

This schema ensures that core business rules are enforced and provides a foundation for building inventory-related APIs.

---

### Entities & Design Decisions

1. **Companies**
   - Stores company information.
   - `name` is unique globally to avoid confusion.
   - `created_at` and `updated_at` track record timestamps.

2. **Warehouses**
   - Each warehouse belongs to a company 
   - `name` is unique per company to prevent duplicate warehouse names.
   - `location` is optional but can store address or city.
   - Cascading deletes ensure that when a company is removed, its warehouses are deleted too.

3. **Suppliers**
   - Stores supplier information 
   - Can supply products to multiple companies.

4. **Products**
   - Products have a global SKU for unique identification.
   - Includes `name`, `description`, `price` (validated as positive), and `is_active`.
   - `created_at` and `updated_at` timestamps allow tracking changes.

5. **Product Bundles**
   - Supports bundles composed of multiple products.
   - Self-referencing many-to-many relationship (`bundle_id` → parent product, `product_id` → child product).
   - `quantity` specifies how many units of each child product are in the bundle.
   - Cascade deletes ensure that removing a bundle removes its composition.

6. **SupplierProducts**
   - Many-to-many relationship between suppliers, companies, and products.
   - Includes optional `supplier_price` for pricing per supplier per company.
   - Primary key ensures uniqueness for each supplier-company-product combination.

7. **Inventory**
   - Tracks the current quantity of each product in each warehouse.
   - `UNIQUE(product_id, warehouse_id)` ensures no duplicate inventory records.
   - `quantity` defaults to 0, reflecting empty stock if not yet added.
   - Foreign keys enforce integrity and cascade deletions.

8. **InventoryHistory**
   - Tracks **all changes to inventory**.
   - Records `quantity_change`, `change_type` (sale, restock, adjustment), `changed_by`, and `created_at`.
   - Allows audit, rollback, and analysis of inventory trends.
   - Cascading delete ensures history is removed if inventory is deleted.

---

### Constraints & Integrity
- **Primary keys** for uniqueness and indexing.
- **Foreign keys** to enforce relationships and prevent orphan records.
- **Unique constraints** to prevent duplicate SKUs, warehouse names, and inventory entries.
- **Check constraints** on price to prevent invalid values.