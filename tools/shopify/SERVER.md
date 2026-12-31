---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: shopify
  displayName: "Shopify"
  version: "1.1.0"
  description: "Shopify e-commerce, products, orders, inventory, and customer management"
  tags: ["shopify", "ecommerce", "inventory", "orders", "products"]
  category: "ecommerce"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "SHOPIFY"
  setupReason: "Authorized via Composio against your Shopify account. The agent calls execute_composio_tool with SHOPIFY_* action names (e.g. SHOPIFY_GET_PRODUCTS, SHOPIFY_GET_PRODUCT, SHOPIFY_CREATE_PRODUCT)."
# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: user_account
defaultOwnerType: user
supportedOwnerTypes: [user, agent]
credentialCardinality: one_per_owner
supportsDelegatedSharing: true
isolationMode: shared_pool
transport:
  # Remote streamable-HTTP. The scoped, per-connected-account Composio MCP URL
  # is resolved automatically at connection time and stored on the
  # connection's transport_config, where the gateway reads it. There is no
  # local command; sessions connect by URL.
  type: "streamable-http"
env:
  # Optional. Leave blank to use your connected account.
  - name: COMPOSIO_API_KEY
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Shopify account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: list_products
    description: "List products"
    category: products
  - name: get_product
    description: "Get product details"
    category: products
  - name: create_product
    description: "Create a product"
    category: products
  - name: update_product
    description: "Update product details"
    category: products
  - name: list_orders
    description: "List orders"
    category: orders
  - name: get_order
    description: "Get order details"
    category: orders
  - name: create_order
    description: "Create a draft order"
    category: orders
  - name: list_inventory
    description: "List inventory levels"
    category: inventory
  - name: update_inventory
    description: "Adjust inventory quantity"
    category: inventory
  - name: list_customers
    description: "List customers"
    category: customers
  - name: get_customer
    description: "Get customer details"
    category: customers
  - name: search_products
    description: "Search products by query"
    category: products
---

# Shopify MCP Server

Provides Shopify Admin API tools for bots that manage e-commerce products, orders, inventory, and customers.

## Auth Model: Composio (SHOPIFY)

This server is backed by the Composio SHOPIFY toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `SHOPIFY_*` action names. The friendly tools above map to these toolkit actions: `list_products` -> `SHOPIFY_GET_PRODUCTS`; `get_product` -> `SHOPIFY_GET_PRODUCT`; `create_product` -> `SHOPIFY_CREATE_PRODUCT`; `update_product` -> `SHOPIFY_UPDATE_PRODUCT`; `list_orders` -> `SHOPIFY_GET_ORDER_LIST`; `get_order` -> `SHOPIFY_GET_ORDER`; `create_order` -> `SHOPIFY_CREATE_ORDER`; `list_inventory` -> `SHOPIFY_GET_INVENTORY_LEVELS`; `update_inventory` -> `SHOPIFY_ADJUST_INVENTORY_LEVEL`; `list_customers` -> `SHOPIFY_LIST_CUSTOMERS`; `get_customer` -> `SHOPIFY_GET_CUSTOMER`; `search_products` -> `SHOPIFY_SEARCH_PRODUCTS`.

## External Requirements

- A **Shopify account**, connected in Composio under the Shopify toolkit.

## Which Bots Use This

- **inventory-tracker** -- Monitors stock levels, triggers reorder alerts, and adjusts inventory quantities
- **accountant** -- Reconciles orders and revenue against financial records
- **customer-support** -- Looks up order status and customer details for support inquiries

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Shopify account under the SHOPIFY toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Shopify server instance across e-commerce bots:

```yaml
mcpServers:
  - ref: "tools/shopify"
    reason: "E-commerce bots need Shopify access for inventory, orders, and customer data"
    config:
      store_domain: "your-store.myshopify.com"
```
