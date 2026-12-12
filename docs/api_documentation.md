# API Documentation

Run the service and open `http://localhost:8000/docs` for generated OpenAPI documentation.

Base prefix: `/api/v1`

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/merchants` | Create a merchant |
| GET | `/merchants` | List merchants |
| GET | `/merchants/{merchant_id}` | Retrieve a merchant |
| POST | `/stores` | Create a store |
| GET | `/stores` | List stores; optionally filter by `merchant_id` |
| GET | `/stores/{store_id}` | Retrieve a store |
| POST | `/integrations` | Register a provider connection |
| GET | `/integrations` | List integrations |
| POST | `/integrations/{connection_id}/sync` | Run a synchronization now |
| GET | `/integrations/{connection_id}/errors` | List recent integration errors |
| GET | `/sync-runs` | List synchronization runs |
| GET | `/sync-runs/{run_id}` | Retrieve a sync run |
| GET | `/stores/{store_id}/catalog` | Search a store catalog |
| GET | `/products/{product_id}` | Retrieve a product |
| GET | `/stores/{store_id}/inventory` | Retrieve store inventory |

## Example workflow

1. Create a merchant with `POST /api/v1/merchants`.
2. Create a store using the returned merchant UUID.
3. Register an integration using `provider_name` (`restaurant`, `supermarket` or `convenience`), merchant/store UUIDs, and the relevant mock API URL.
4. Trigger `POST /api/v1/integrations/{connection_id}/sync`.
5. Inspect the returned run counters and query `/api/v1/stores/{store_id}/catalog`.

For a local Docker Compose deployment, mock API base URLs are `http://restaurant-api:8001`, `http://supermarket-api:8002` and `http://convenience-api:8003` from inside the Docker network.
