### Approach

1. **Get all warehouses for the company**  
  

2. **Get inventory for all products in those warehouses**  
    the system fetches all inventory records for the products stored there. 

3. **Filter products below low-stock threshold**  
   Only products whose inventory quantity is below this threshold are considered for alerts.

4. **Include only products with recent sales activity**  
   Products are checked for recent sales in the last 30 days using the inventory history table. Products with no recent sales are skipped to prevent unnecessary alerts for items that aren’t actively selling.

5. **Calculate days until stockout**  
   For each low-stock product, the system estimates how many days the current stock will last based on average daily sales. This helps prioritize which products need urgent restocking.

6. **Attach supplier information for reordering**  
   Supplier details for the product are retrieved from the supplier-product mapping. This allows the company to know which supplier to contact for restocking.

7. **Return alerts in the specified JSON format**  
   The final output includes product, warehouse, stock, threshold, days until stockout, and supplier info. A total alert count is also included to summarize the number of low-stock items.


### Assumptions

- Products have a `low_stock_threshold`; if missing, a default of 10 is used.  
- Recent sales are defined as sales in the last 30 days.  
- If a product has multiple suppliers, only the first supplier is returned.  
- Days until stockout defaults to 1/day if no sales data exists.  
- Negative inventory is allowed and treated as backorders.

---

### Edge Cases Handled

- No warehouses exist for a company → returns an empty alerts list.  
- Products with no recent sales are skipped to avoid false alerts.  
- Missing low-stock thresholds are replaced with a default value.  
- Negative or zero inventory is handled correctly in calculations.  
- Products with multiple suppliers → first supplier is used for simplicity.