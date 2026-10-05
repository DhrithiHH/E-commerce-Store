# 🎯 **E-Commerce Store - Technical Project Showcase**

An end-to-end technical case study and architectural breakdown of a full-stack B2C e-commerce platform built with **React 18**, **FastAPI**, **SQLAlchemy ORM**, **PostgreSQL**, **Cloudinary**, and **Razorpay**.

---

## 📋 **Executive Summary**

This project is a multi-tier, full-stack e-commerce web application designed for **localhost development and technical demonstration**. It decouples customer shopping interactions from administrative store management using two distinct React single-page applications (SPAs), both backed by a unified FastAPI REST service connected to a relational PostgreSQL database.

* **Primary Stack**: React 18, FastAPI 0.104+, SQLAlchemy, PostgreSQL, Tailwind CSS
* **Cloud & Payment Integrations**: Cloudinary SDK (Image hosting) & Razorpay SDK (Optional payments)
* **Localhost Endpoints**:
  * **Customer Storefront**: `http://localhost:3000`
  * **Admin Management Panel**: `http://localhost:5030`
  * **FastAPI REST Service**: `http://localhost:8000`
  * **Swagger OpenAPI Docs**: `http://localhost:8000/docs`
  * **PostgreSQL Database**: `localhost:5432` (`ecommerce`)

---

## 🎯 **Project Engineering Goals**

The project was architected to demonstrate core full-stack software engineering principles:

* ✅ **Decoupled Architecture**: Independent customer and admin frontend SPAs consuming a unified REST backend.
* ✅ **Relational Data Modeling**: Data persistence in PostgreSQL with foreign keys and unique constraints.
* ✅ **Stateless Authentication**: JWT bearer tokens signed via PyJWT (`HS256`) with `bcrypt` password hashing.
* ✅ **Backend-Enforced RBAC**: Server-side role validation distinguishing customer and administrative privileges.
* ✅ **Database-Persisted State**: User carts, favorites, catalog items, and orders persisted across browser sessions.
* ✅ **Transactional Order Creation**: Atomic order creation and cart clearing within single database transactions.
* ✅ **Third-Party Offloading**: Product image uploads streamed to Cloudinary, returning secure HTTPS URLs.
* ✅ **Defensive Payment Design**: Server-side cryptographic signature verification with graceful fallback handling when payment credentials are missing.

---

## 🏗️ **Technical Architecture**

```mermaid
graph TB
    subgraph "Frontend Layer (React 18 SPAs)"
        A["🛒 Customer Frontend<br/>(localhost:3000)"]
        B["👨‍💼 Admin Panel<br/>(localhost:5030)"]
    end

    subgraph "Backend API Layer (FastAPI)"
        C["⚡ FastAPI REST Service<br/>(localhost:8000)"]
    end

    subgraph "Database & Storage Layer"
        D[("🐘 PostgreSQL DB<br/>(localhost:5432)")]
        E["☁️ Cloudinary SDK<br/>(Product Images)"]
        F["💳 Razorpay SDK<br/>(Optional Payments)"]
    end

    A -->|Axios REST / JWT| C
    B -->|Axios REST / JWT| C
    C -->|SQLAlchemy / psycopg2| D
    C -->|HTTPS API| E
    C -->|HTTPS API| F
```

### **Architectural Characteristics**
* **Monolithic API**: Single FastAPI application hosting all business logic under `/api/v1` routes.
* **Stateless Session Control**: JWT access tokens eliminate server-side session state overhead.
* **Separation of Concerns**: Frontends handle UI rendering and user state; the backend manages authorization, data validation, business logic, and database persistence.

---

## 🛍️ **Customer Experience & Feature Implementation**

### 1. **Product Discovery & Navigation**
* **Product Catalog**: Paginated listing (`GET /api/v1/products`) supporting search, category filters, price sliders, and sorting (by name, price, or rating).
* **Auto-Complete Suggestions**: Search suggestions endpoint (`/api/v1/products/search/suggestions`) returning matching product titles and category names.
* **Product Detail View**: Complete product metadata display including price, description, rating, and stock availability.

### 2. **Authentication System**
* **Customer Registration & Login**: Users register via `/api/v1/auth/signup` and authenticate via `/api/v1/auth/login`.
* **JWT Storage & Injection**: Access tokens stored in client `localStorage` and automatically injected into request headers by Axios interceptors (`Authorization: Bearer <token>`).
* **Profile Sync**: `/api/v1/auth/me` validates the token and populates user session state.

### 3. **Persistent Shopping Cart**
* **PostgreSQL Storage**: Cart items are stored in the `cart_items` table, persisting across browser refreshes and logins.
* **Quantity & Uniqueness Control**: Database enforces `UniqueConstraint('user_id', 'product_id')` to prevent duplicate rows per product.
* **Server-Side Financials**: Automatic calculation of subtotal, tax (8%), shipping ($5.99 under $50, free over $50), and order total.

### 4. **Product Favorites**
* **Persistent Wishlist**: Users can heart/unheart products. Persisted in PostgreSQL `favorites` table.
* **Header Synchronization**: The header counter listens for custom browser events (`window.dispatchEvent(new CustomEvent('favoritesUpdated'))`) dispatched upon favorite additions/removals to sync the badge count.

### 5. **Order Placement & Checkout**
* **Shipping Address Capture**: Form capturing recipient name, address, city, state, zip code, and contact phone.
* **Server-Side Price Calculation**: Order pricing is derived directly from PostgreSQL product records server-side, ignoring client-submitted price overrides.
* **Transactional Processing**: Order creation and cart clearing run inside a single database transaction (`db.commit()`).

---

## 👨‍💼 **Admin Experience & Management Capabilities**

### 1. **Administrative Authentication & RBAC**
* **Admin Login**: Dedicated authentication route loading `admin_token` into `localStorage`.
* **Route Protection**: React Router `ProtectedRoute` guards administrative components, while backend routes enforce `require_admin()` checking `user.role == "admin"`.

### 2. **Dashboard Analytics**
* Metrics computed directly via database aggregate queries:
  * `total_products`: Total inventory count
  * `total_orders`: Cumulative order count
  * `total_revenue`: Sum of placed order totals
  * `pending_orders`: Orders requiring fulfillment
  * `low_stock_products`: Products with inventory stock < 10 units

### 3. **Product Inventory Management (CRUD)**
* **Create/Update/Delete**: Full management of product title, description, category, price, stock, and ratings.
* **Cloudinary Image Upload**: Direct upload mechanism streaming images from the browser through the backend to Cloudinary.

### 4. **Order Fulfillment**
* View all customer orders with itemized product details and shipping information.
* Update order status across the fulfillment lifecycle: `pending` ➔ `confirmed` ➔ `shipped` ➔ `delivered`.

---

## 🔐 **Authentication & Authorization Architecture**

```
[Client Request] ──(Email/Password)──> [FastAPI /auth/login]
                                              │
                                       (Verify Bcrypt Hash)
                                              │
                                        (Generate JWT)
                                              │
[Protected Request] ──(Bearer Token)──> [FastAPI Router]
                                              │
                                     (jwt.decode & Verify Exp)
                                              │
                                      (Fetch User from DB)
                                              │
                                    (Check Role == 'admin'?)
                                       /              \
                                (Yes / 200 OK)    (No / 403 Forbidden)
```

### **Security Controls**
* **Password Security**: Passlib with `bcrypt` password hashing (`CryptContext`).
* **JWT Access Tokens**: PyJWT signature validation with configurable expiration (`access_token_expire_minutes: 30`).
* **Server-Enforced Authorization**: `require_admin()` dependency rejects non-admin users with **HTTP 403 Forbidden** and unauthenticated requests with **HTTP 401 Unauthorized**.

---

## 📊 **Database Design & Entity Relationships**

The application uses **PostgreSQL** managed via **SQLAlchemy ORM** (`backend/app/models.py`).

```
+-------------------+        +--------------------+        +--------------------+
|       User        |        |      Product       |        |       Order        |
+-------------------+        +--------------------+        +--------------------+
| id (PK)           |<---+   | id (PK)            |<---+   | id (PK)            |
| email (Unique)    |    |   | name               |    |   | user_id (FK) ------+---> User.id
| name              |    |   | description        |    |   | status             |
| password_hash     |    |   | price              |    |   | subtotal           |
| role              |    |   | category           |    |   | tax                |
| created_at        |    |   | image_url          |    |   | shipping           |
| updated_at        |    |   | stock              |    |   | total              |
+-------------------+    |   | rating             |    |   | shipping_address   |
  |              |       |   | created_at         |    |   | payment_method     |
  |              |       |   +--------------------+    |   +--------------------+
  |              v       |          ^         ^        |             ^
  |      +---------------+--+       |         |        |             |
  |      |     CartItem     |       |         |        v             |
  |      +------------------+       |         |   +--------------------+
  |      | id (PK)          |       |         |   |     OrderItem      |
  |      | user_id (FK)     |       |         |   +--------------------+
  |      | product_id (FK) -+-------+         |   | id (PK)            |
  |      | quantity         |                 |   | order_id (FK) -----+---+
  +----->| created_at       |                 |   | product_id         |
         +------------------+                 |   | name, price        |
                                              |   | quantity, subtotal |
         +------------------+                 |   +--------------------+
         |     Favorite     |                 |
         +------------------+                 |
         | id (PK)          |                 |
         | user_id (FK) ----+---> User.id     |
         | product_id (FK) -+-----------------+
         | created_at       |
         +------------------+
```

### **Database Schema Constraints**
1. **`users`**: Primary key `id` (string), unique indexed `email`.
2. **`cart_items`**: `UniqueConstraint('user_id', 'product_id')` ensures one cart row per user/product pair.
3. **`favorites`**: `UniqueConstraint('user_id', 'product_id')` prevents duplicate favoriting.
4. **`payments`**: Foreign key to `orders.id` with unique constraint to enforce one payment record per order.

---

## 🖼️ **Cloudinary Image Integration**

Product image uploads bypass local server storage by integrating directly with **Cloudinary**:

```
[Admin Panel] ──(File Upload)──> [FastAPI /upload/image] ──(Cloudinary SDK)──> [Cloudinary Storage]
                                                                                      │
                                                                                (secure_url)
                                                                                      │
[PostgreSQL Database] <──(Product.image_url)── [FastAPI Backend] <───────────────────┘
```

* **SDK Integration**: Backend configures Cloudinary SDK via `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, and `CLOUDINARY_API_SECRET`.
* **Execution**: Admin uploads image ➔ backend calls `cloudinary.uploader.upload()` ➔ receives HTTPS `secure_url` ➔ updates PostgreSQL `Product.image_url`.
* **Development Fallback**: Local filesystem storage under `uploads/` is implemented as a local development fallback when Cloudinary credentials are missing from `.env`, rather than the primary cloud image architecture.

---

## 💳 **Razorpay Payment Integration**

The application includes structural backend support for **Razorpay**:

* **Payment Configuration**: `GET /api/v1/orders/payment-config` exposes whether keys are configured.
* **Order Creation**: `POST /api/v1/orders/{order_id}/razorpay` generates a Razorpay order ID.
* **Signature Verification**: `POST /api/v1/orders/verify-payment` cryptographically verifies the HMAC-SHA256 signature using `client.utility.verify_payment_signature()`. Payment state is never trusted from the client.

### **Optional / Configurable Behavior**
* Razorpay credentials are **optional** for local development.
* If credentials are empty in `.env`:
  - `GET /api/v1/orders/payment-config` returns `{"razorpay_configured": false}`.
  - Payment endpoints return **HTTP 503 Service Unavailable** with detail: `"Online payment is currently unavailable. Razorpay is not configured."`
  - The Checkout UI handles the 503 response gracefully, displaying an online payment unavailable notice while keeping all other e-commerce functions usable.

---

## 🔧 **REST API Reference**

All endpoints are versioned under `/api/v1` and documented via Swagger UI (`http://localhost:8000/docs`).

| Module | Method | Path | Auth Required | Purpose |
| :--- | :--- | :--- | :---: | :--- |
| **Auth** | `POST` | `/api/v1/auth/signup` | Public | Register customer account |
| | `POST` | `/api/v1/auth/login` | Public | Authenticate user & receive JWT |
| | `GET` | `/api/v1/auth/me` | Authenticated | Fetch current user session |
| **Products** | `GET` | `/api/v1/products` | Public | Paginated product listing with filters |
| | `GET` | `/api/v1/products/categories` | Public | List distinct categories |
| | `GET` | `/api/v1/products/featured` | Public | Fetch featured products |
| | `GET` | `/api/v1/products/search/suggestions` | Public | Auto-complete search suggestions |
| | `GET` | `/api/v1/products/{id}` | Public | Get product details |
| **Cart** | `GET` | `/api/v1/cart` | Authenticated | Retrieve cart & totals |
| | `POST` | `/api/v1/cart/add` | Authenticated | Add item / increment quantity |
| | `PUT` | `/api/v1/cart/items/{id}` | Authenticated | Update item quantity |
| | `DELETE` | `/api/v1/cart/items/{id}` | Authenticated | Remove item from cart |
| | `DELETE` | `/api/v1/cart` | Authenticated | Clear user cart |
| **Favorites** | `GET` | `/api/v1/favorites` | Authenticated | List favorited products |
| | `POST` | `/api/v1/favorites/{id}` | Authenticated | Add product to favorites |
| | `DELETE` | `/api/v1/favorites/{id}` | Authenticated | Remove product from favorites |
| | `GET` | `/api/v1/favorites/check/{id}` | Authenticated | Check favorite status |
| **Orders** | `POST` | `/api/v1/orders` | Authenticated | Create order from cart |
| | `GET` | `/api/v1/orders` | Authenticated | Fetch order history |
| | `GET` | `/api/v1/orders/payment-config` | Public | Get Razorpay status |
| | `GET` | `/api/v1/orders/{id}` | Authenticated | Fetch order detail |
| | `POST` | `/api/v1/orders/{id}/razorpay` | Authenticated | Create Razorpay order |
| | `POST` | `/api/v1/orders/verify-payment` | Authenticated | Verify HMAC payment signature |
| **Admin** | `GET` | `/api/v1/admin/stats` | Admin Only | Store summary analytics |
| | `GET` | `/api/v1/admin/products` | Admin Only | Manage products catalog |
| | `POST` | `/api/v1/admin/products` | Admin Only | Create new product |
| | `PUT` | `/api/v1/admin/products/{id}` | Admin Only | Edit existing product |
| | `DELETE` | `/api/v1/admin/products/{id}` | Admin Only | Delete product |
| | `GET` | `/api/v1/admin/orders` | Admin Only | List customer orders |
| | `PUT` | `/api/v1/admin/orders/{id}` | Admin Only | Update order status |
| **Upload** | `POST` | `/api/v1/upload/image` | Authenticated | Upload image to Cloudinary |

---

## 📸 **Visual Application Showcase**

### **Customer Storefront**

#### 🏠 Homepage
![Homepage](frontend/public/screenshots/homepage.png)

#### 🛍️ Product Catalog & Filters
![Product Listing](frontend/public/screenshots/listing.png)

#### 📱 Product Detail View
![Product Detail](frontend/public/screenshots/product-detail.png)

#### 🛒 Shopping Cart Drawer
![Cart Drawer](frontend/public/screenshots/cart-drawer.png)

#### 💳 Checkout Flow
![Checkout](frontend/public/screenshots/checkout.png)

#### 🔐 Customer Login
![Login](frontend/public/screenshots/login.png)

---

### **Admin Management Panel**

#### 🔑 Admin Authentication
![Admin Login](admin-frontend/public/screenshots/admin-login.png)

#### 📊 Dashboard Statistics
![Admin Dashboard](admin-frontend/public/screenshots/admin-dashboard.png)

#### 📦 Product CRUD & Image Upload
![Admin Products](admin-frontend/public/screenshots/admin-products.png)

#### 📋 Order Lifecycle Fulfillment
![Admin Orders](admin-frontend/public/screenshots/admin-orders.png)

---

### **Backend API Documentation**

#### 📚 Interactive Swagger UI
![API Docs](backend/screenshots/api-docs.png)

#### 🔧 Version & Health Check
![API Version](backend/screenshots/api-version.png)

---

## 📁 **Repository Directory Structure**

```
E-commerce-Store/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── admin.py
│   │   │   ├── auth.py
│   │   │   ├── cart.py
│   │   │   ├── favorites.py
│   │   │   ├── orders.py
│   │   │   ├── products.py
│   │   │   └── upload.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   └── models.py
│   ├── screenshots/
│   ├── .env
│   ├── init.sql
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── screenshots/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
├── admin-frontend/
│   ├── public/
│   │   └── screenshots/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
├── README.md
└── PROJECT_SHOWCASE.md
```

---

## 🏆 **Verified Technical Achievements**

* ✅ **Decoupled Architecture**: 2 React SPAs communicating cleanly with 1 FastAPI backend over REST.
* ✅ **Relational Data Integrity**: PostgreSQL tables with foreign keys and unique constraints.
* ✅ **Database-Persisted Cart & Favorites**: Persistent user state across browser sessions.
* ✅ **Stateless Authentication**: JWT bearer tokens signed via PyJWT (`HS256`).
* ✅ **Server-Enforced RBAC**: `require_admin()` enforces backend role checks for administrative endpoints.
* ✅ **Cloudinary Media Uploads**: Backend streaming image upload returning HTTPS URLs stored in PostgreSQL.
* ✅ **Cryptographic Payment Verification**: HMAC-SHA256 signature verification for Razorpay orders.
* ✅ **Graceful 503 Fallback**: Unconfigured payment keys produce user-friendly unavailable notices instead of 500 crashes.

---

## 🧠 **Engineering Decisions**

### **1. Why FastAPI instead of Django or Flask?**
FastAPI was selected for Python-based backend development due to its automatic request validation with Pydantic, dependency injection framework (e.g., `get_db`, `verify_token`), clear REST route structuring, and self-documenting OpenAPI/Swagger integration.

### **2. Why PostgreSQL over MongoDB?**
E-commerce domains require relational structure (foreign keys between users, orders, cart items, and products) and ACID transactional guarantees during checkout.

### **3. Why SQLAlchemy ORM?**
SQLAlchemy decouples SQL dialect details from Python domain logic, prevents SQL injection through parameterized queries, and handles object relational mapping cleanly.

### **4. Why JWT Authentication?**
JWTs provide stateless authentication, allowing the backend to verify user identity without querying a session store on every request.

### **5. Why Server-Side Order Price Calculation?**
Client-submitted product prices can be manipulated. Computing order subtotal, tax, shipping, and total server-side from PostgreSQL product prices prevents client-side price manipulation.

### **6. Why Cloudinary for Product Images?**
Cloudinary provides external image storage and secure HTTPS image URLs, offloading binary file storage from the application database.

---

## ⚠️ **Current Scope & Limitations**

* **Localhost Scope**: Designed for local development and technical assessment.
* **Schema Migrations**: Tables initialized via SQLAlchemy `create_all()`; Alembic migration scripts are not currently configured.
* **Token Invalidation**: Access tokens expire via the `exp` claim; server-side token revocation database is not present.

---

## 🔮 **Future Roadmap**

* 🚀 **Alembic Migrations**: Implement database migration tracking for schema changes.
* 🛡️ **Rate Limiting**: Integrate `slowapi` rate limiting on authentication routes.
* 📦 **Redis Caching**: Cache product list responses and search suggestions.
* 🔄 **Payment Webhooks**: Add asynchronous Razorpay webhook handling.

---

## 👨‍💻 **Developer**

**Dhrithi H H**
* **GitHub**: [https://github.com/DhrithiHH](https://github.com/DhrithiHH)
* **LinkedIn**: [https://www.linkedin.com/in/dhrithi-h-h-609b08291](https://www.linkedin.com/in/dhrithi-h-h-609b08291)

---

*Built with Python, FastAPI, React, SQLAlchemy, and PostgreSQL.*
