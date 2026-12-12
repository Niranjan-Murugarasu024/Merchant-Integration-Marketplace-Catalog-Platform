# Database Schema

The schema is a normalized marketplace-oriented model. UUID primary keys are used for internal entities. External merchant identifiers are stored separately in `external_id_mappings`.

## Main entities

- `merchants` 1:N `stores`
- `merchants` 1:N `catalogs` and `products`
- `catalogs` 1:N `categories`; categories support a parent category
- `products` 1:N `product_variants`
- `stores` 1:N `store_listings`; each listing points to a product variant and catalog
- `store_listings` 1:N `prices`; only one current price should have `valid_to IS NULL`
- `store_listings` 1:1 `inventory`
- Restaurant-specific `menus` contain `menu_sections`, `menu_items`, `modifier_groups` and `modifier_options`
- `integration_connections` 1:N `external_id_mappings` and `sync_runs`
- `sync_runs` 1:N `raw_ingestion_records` and `sync_errors`

## Integrity rules

- Product prices must be non-negative.
- Inventory quantity must be null or non-negative.
- One catalog of a given type is stored per merchant/store pair.
- One category name is stored per catalog.
- One product SKU is unique per product.
- A store may list a variant only once.
- An external ID is unique per connection and entity type.
- A store-specific inventory row is unique per listing.

## Important modeling notes

- Product identity is merchant-scoped; a matching name or barcode does not automatically merge products from different merchants.
- Price and availability are store-listing properties, not global product attributes.
- The generic `external_id_mappings.internal_entity_id` is intentionally polymorphic. Application code validates the referenced entity type; a future production schema could use separate mapping tables per entity type to enforce a conventional foreign key.
- Historical prices are retained by closing the previous row and inserting a new row when a price changes.
- Raw payloads are stored as JSON. A production implementation should define retention, encryption and redaction policies.
