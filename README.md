# 🛒 **E-Commerce Store - Full Stack Application**

[![React](https://img.shields.io/badge/React-18.0-blue?logo=react&logoColor=white)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-blue?logo=postgresql&logoColor=white)](https://postgresql.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.3-blue?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-yellow?logo=python&logoColor=white)](https://python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A modern, full-stack B2C e-commerce application built with **React**, **FastAPI**, **SQLAlchemy**, and **PostgreSQL**, featuring a dedicated administrative management panel, persistent shopping cart and favorites, Cloudinary image hosting, and an optional Razorpay payment gateway integration.

---

## 📋 **Table of Contents**

- [📖 Overview](#-overview)
- [🏗️ Architecture](#️-architecture)
- [🛠️ Tech Stack](#️-tech-stack)
- [✨ Key Features](#-key-features)
- [📸 Screenshots](#-screenshots)
- [📊 Database Schema & ORM Models](#-database-schema--orm-models)
- [🔒 Authentication & Authorization (RBAC)](#-authentication--authorization-rbac)
- [🖼️ Image Uploads with Cloudinary](#️-image-uploads-with-cloudinary)
- [💳 Payments with Razorpay](#-payments-with-razorpay)
- [🔧 API Reference](#-api-reference)
- [⚙️ Environment Variables](#️-environment-variables)
- [🚀 Local Development Setup](#-local-development-setup)
- [🧪 Testing & Verification](#-testing--verification)
- [🔒 Security Implementation](#-security-implementation)
- [⚠️ Current Scope & Limitations](#️-current-scope--limitations)
- [👨‍💻 Developer](#-developer)

---

## 📖 **Overview**

This project is a multi-tier, full-stack e-commerce web application designed for localhost development, demonstration, and technical assessment. It decouples the customer shopping experience from administrative store management through two distinct single-page React applications, both powered by a unified FastAPI REST backend connected to a relational PostgreSQL database.

### **Local Service Endpoints**
- **Customer Storefront**: [http://localhost:3000](http://localhost:3000)
- **Admin Panel**: [http://localhost:5030](http://localhost:5030)
- **FastAPI REST Backend**: [http://localhost:8000](http://localhost:8000)
- **Interactive API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **PostgreSQL Database**: `localhost:5432` (`ecommerce` database)

---

## 🏗️ **Architecture**

```
+------------------------------------+       +-----------------------------------+
|      Customer React Frontend       |       |        Admin React Frontend       |
|      (Port 3000 / Axios / SPA)     |       |     (Port 5030 / Axios / SPA)     |
+------------------------------------+       +-----------------------------------+
                  |                                            |
                  | HTTP REST (JSON)                           | HTTP REST (JSON)
                  +---------------------+----------------------+
                                        |
                                        v
                    +---------------------------------------+
                    |            FastAPI Backend            |
                    |     (Port 8000 / Uvicorn Monolith)    |
                    +---------------------------------------+
                      |                 |                 |
         SQLAlchemy / |                 | Cloudinary SDK  | Razorpay SDK
            psycopg2  |                 | (HTTPS API)     | (HTTPS API)
                      v                 v                 v
            +------------------+  +------------+   +------------+
            | PostgreSQL DB    |  | Cloudinary |   |  Razorpay  |
            | (Port 5432)      |  | (Images)   |   | (Payments) |
            +------------------+  +------------+   +------------+
```

### **Architectural Highlights**
* **Decoupled Monolith**: Both the Customer and Admin React SPAs communicate directly via REST APIs with the single FastAPI instance.
* **Database-Persisted State**: Shopping cart items, product favorites, user profiles, product catalogs, and orders are fully persisted in PostgreSQL (payment records are supported in PostgreSQL when Razorpay payments are configured and used).
* **Cloudinary Image Storage**: Product images are uploaded directly from the Admin Panel through the backend to Cloudinary, with returned secure HTTPS image URLs saved in PostgreSQL.

---

## 🛠️ **Tech Stack**

### **Customer Frontend (`frontend/`)**
* **Framework**: React 18 (Create React App)
* **Routing**: React Router v6
* **HTTP Client**: Axios with request/response interceptors (automatic Bearer JWT injection & 401 redirect)
* **State Management**: React Context API (`AuthContext`, `CartContext`)
* **Styling**: Tailwind CSS & Lucide Icons

### **Admin Frontend (`admin-frontend/`)**
* **Framework**: React 18 (Create React App)
* **Routing**: React Router v6 with `ProtectedRoute` navigation guards
* **HTTP Client**: Axios with multipart form handling and auth interceptors
* **State Management**: React Context API (`AdminAuthContext`)
* **Styling**: Tailwind CSS

### **FastAPI Backend (`backend/`)**
* **Framework**: FastAPI 0.104+ on Uvicorn ASGI Server
* **ORM & Database**: SQLAlchemy with `psycopg2-binary` driver
* **Data Validation**: Pydantic & Pydantic Settings
* **Authentication**: PyJWT (HS256) & Passlib with `bcrypt` password hashing
* **Third-Party Integrations**: Cloudinary SDK, Razorpay SDK

---

## ✨ **Key Features**

### 🛍️ **Customer Storefront**
- **User Authentication**: Registration, JWT login, profile endpoint (`/me`), persistent local storage auth session.
- **Product Discovery**: Paginated product listing, case-insensitive title/description search, category filtering, min/max price filtering, and sorting by name, price, or rating.
- **Search Suggestions**: Instant auto-complete endpoint (`/search/suggestions`) returning matching product names and categories.
- **Product Details**: Dedicated product view with detailed descriptions, pricing, stock levels, and ratings.
- **Persistent Shopping Cart**: PostgreSQL-backed shopping cart. Add items, update quantities, remove items, or clear cart. Automatic server-side calculation of subtotal, 8% tax, and shipping ($5.99 under $50, free over $50).
- **Favorites System**: Heart/unheart products with database persistence and browser event-driven header counter badge sync.
- **Order Placement**: Checkout form capturing shipping address details. Database transaction creates `Order` and `OrderItems` while clearing the user's cart.
- **Order History**: User order tracking with itemized breakdowns and shipping address details.

### 👨‍💼 **Admin Panel**
- **Protected Dashboard**: Admin-only login with `ProtectedRoute` guards checking database `user.role == "admin"`.
- **Store Analytics**: Current summary statistics for `total_products`, `total_orders`, `total_revenue`, `pending_orders`, and `low_stock_products` (< 10 units).
- **Product CRUD**: Add new products, update existing metadata/stock/prices, and delete products.
- **Cloudinary Image Upload**: Upload product images directly to Cloudinary with secure URL generation and automatic form preview.
- **Order Management**: Review all customer orders, filter by status (`pending`, `confirmed`, `shipped`, `delivered`), and update order fulfillment status.

---

## 📸 **Screenshots**

### **Customer Experience**

#### 🏠 Homepage
![Homepage](frontend/public/screenshots/homepage.png)
*Landing page featuring hero section, featured top-rated products, and responsive layout.*

#### 🛍️ Product Listing & Filtering
![Product Listing](frontend/public/screenshots/listing.png)
*Product catalog with category filtering, price sliders, search, and heart/favorite toggles.*

#### 📱 Product Detail Page
![Product Detail](frontend/public/screenshots/product-detail.png)
*Detailed product information, stock availability, ratings, and add-to-cart controls.*

#### 🛒 Shopping Cart Drawer
![Cart Drawer](frontend/public/screenshots/cart-drawer.png)
*Interactive cart drawer displaying database-persisted cart items and subtotal summary.*

#### 💳 Checkout Flow
![Checkout](frontend/public/screenshots/checkout.png)
*Order placement checkout capturing shipping information and total breakdown.*

#### 🔐 Customer Login
![Login](frontend/public/screenshots/login.png)
*Customer authentication with JWT session issuance.*

---

### **Admin Management Panel**

#### 🔑 Admin Login
![Admin Login](admin-frontend/public/screenshots/admin-login.png)
*Dedicated administrative login screen.*

#### 📊 Admin Analytics Dashboard
![Admin Dashboard](admin-frontend/public/screenshots/admin-dashboard.png)
*Current overview of revenue, order volume, product inventory, and low-stock warnings.*

#### 📦 Product CRUD & Image Upload
![Admin Products](admin-frontend/public/screenshots/admin-products.png)
*Product catalog management interface with Cloudinary image upload capability.*

#### 📋 Order Fulfillment & Status Updates
![Admin Orders](admin-frontend/public/screenshots/admin-orders.png)
*Order listing and status lifecycle management (`pending` ➔ `confirmed` ➔ `shipped` ➔ `delivered`).*

---

### **Backend API & Swagger Documentation**

#### 📚 Interactive Swagger UI
![API Docs](backend/screenshots/api-docs.png)
*Auto-generated FastAPI Swagger documentation available at `/docs`.*

#### 🔧 Health & Version Endpoints
![API Version](backend/screenshots/api-version.png)
*API health check (`/health`) and version endpoints.*

---

## 📊 **Database Schema & ORM Models**

The database is built on **PostgreSQL** using SQLAlchemy models (`backend/app/models.py`).

```
+------------------+       +-------------------+       +--------------------+
|      users       |       |     products      |       |       orders       |
+------------------+       +-------------------+       +--------------------+
| id (PK)          |<---+  | id (PK)           |<---+  | id (PK)            |
| email (Unique)   |    |  | name              |    |  | user_id (FK) ------+---> users.id
| name             |    |  | description       |    |  | status             |
| password_hash    |    |  | price             |    |  | subtotal           |
| role             |    |  | category          |    |  | tax                |
| created_at       |    |  | image_url         |    |  | shipping           |
| updated_at       |    |  | stock             |    |  | total              |
+------------------+    |  | rating            |    |  | shipping_address   |
  |              |      |  | created_at        |    |  | payment_method     |
  |              |      |  | updated_at        |    |  | created_at         |
  |              |      |  +-------------------+    |  | updated_at         |
  |              |      |         ^          ^      |  +--------------------+
  |              v      |         |          |      |            ^
  |      +--------------+--+      |          |      |            |
  |      |   cart_items    |      |          |      v            |
  |      +-----------------+      |      +-------------------+   |
  |      | id (PK)         |      |      |    order_items    |   |
  |      | user_id (FK)    |      |      +-------------------+   |
  |      | product_id (FK)-+------+      | id (PK)           |   |
  |      | quantity        |             | order_id (FK) ----+---+
  |      | created_at      |             | product_id        |
  |      +-----------------+             | name, price       |
  |                                      | quantity, subtotal|
  v                                      +-------------------+
+--------------------+
|     favorites      |
+--------------------+
| id (PK)            |
| user_id (FK)       |
| product_id (FK)----+---> products.id
| created_at         |
+--------------------+
```

### **Key Entity Definitions**
1. **`User`** (`users`): System users with `role` set to `"customer"` or `"admin"`.
2. **`Product`** (`products`): Store catalog items storing `price`, `stock`, `rating`, and Cloudinary `image_url`.
3. **`CartItem`** (`cart_items`): User cart entries. Enforces a `UniqueConstraint('user_id', 'product_id')` to prevent duplicate rows per product.
4. **`Favorite`** (`favorites`): Saved user items with a `UniqueConstraint('user_id', 'product_id')`.
5. **`Order`** (`orders`): Purchase orders recording financial totals, `shipping_address` JSON, and fulfillment `status`.
6. **`OrderItem`** (`order_items`): Line items snapshotting product price and quantity at the time of purchase.
7. **`Payment`** (`payments`): Stores Razorpay payment transaction details (`razorpay_order_id`, `razorpay_payment_id`, `razorpay_signature`) when the Razorpay integration is configured and used.

---

## 🔒 **Authentication & Authorization (RBAC)**

### **Authentication Flow**
1. **Registration / Login**: Customer or admin submits credentials to `/api/v1/auth/signup` or `/api/v1/auth/login`.
2. **Password Verification**: Passlib verifies the plain password against the stored `bcrypt` hash (`User.password_hash`).
3. **JWT Token Issuance**: Backend generates a signed JSON Web Token containing `{"sub": user_id}` with an expiration timestamp (`HS256` algorithm).
4. **Axios Interceptor**: React frontends save the token in `localStorage` and inject it into request headers:
   ```http
   Authorization: Bearer <jwt_access_token>
   ```
5. **Backend Dependency**: FastAPI routes verify the token using `verify_token` in `app/routers/auth.py`.

### **Role-Based Authorization (RBAC)**
- Administrative endpoints (`/api/v1/admin/*`) enforce the `require_admin` dependency (`app/routers/admin.py:53`).
- The backend checks `User.role` in PostgreSQL:
  - If `role != "admin"` ➔ returns **HTTP 403 Forbidden**.
  - If no token is provided ➔ returns **HTTP 401 Unauthorized**.

---

## 🖼️ **Image Uploads with Cloudinary**

Cloudinary is the primary external image-storage integration for product media:

```
[Admin Frontend] ──(FormData File)──> [FastAPI Backend (/upload/image)] ──(Cloudinary SDK)──> [Cloudinary Cloud]
                                                                                                    │
                                                                                              (secure_url)
                                                                                                    │
[PostgreSQL Database] <──(Product.image_url)── [FastAPI Backend] <─────────────────────────────────┘
```

1. Admin selects a file (`.jpg`, `.png`, `.webp`, `.gif`, <= 5MB) in the Admin Panel product creation/edit form.
2. The file is posted to `POST /api/v1/upload/image`.
3. When `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, and `CLOUDINARY_API_SECRET` are configured in `.env`, the backend streams the file to Cloudinary via `cloudinary.uploader.upload()`.
4. Cloudinary returns a secure HTTPS URL (`res["secure_url"]`), which FastAPI stores in the PostgreSQL `Product.image_url` column.
5. **Development Fallback**: Local filesystem storage under `uploads/` is available for development when Cloudinary credentials are not configured.

---

## 💳 **Payments with Razorpay**

The backend contains a structural integration with **Razorpay**:

* **Configuration Endpoint**: `GET /api/v1/orders/payment-config` checks if `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` are set.
* **Order Creation**: `POST /api/v1/orders/{order_id}/razorpay` initiates a Razorpay payment order.
* **Signature Verification**: `POST /api/v1/orders/verify-payment` performs cryptographic **HMAC-SHA256 signature verification** on the backend using `client.utility.verify_payment_signature()`. Payment state is never trusted directly from the client.

### **Optional / Configurable Behavior**
* Razorpay credentials are **optional** for local development.
* When Razorpay keys are omitted from `.env`:
  - `GET /api/v1/orders/payment-config` returns `{"razorpay_configured": false}`.
  - Payment endpoints return **HTTP 503 Service Unavailable** with detail: `"Online payment is currently unavailable. Razorpay is not configured."`
  - The Checkout UI detects this state and displays a user-friendly notice, allowing the rest of the application (browsing, cart, order creation) to be tested without live API keys.

---

## 🔧 **API Reference**

All API routes are prefixed under `/api/v1`.

### **Authentication (`app/routers/auth.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/signup` | Public | Register a new customer account |
| `POST` | `/api/v1/auth/login` | Public | Authenticate user & receive JWT token |
| `POST` | `/api/v1/auth/logout` | Public | User logout notice |
| `GET` | `/api/v1/auth/me` | Authenticated | Retrieve current user profile |
| `POST` | `/api/v1/auth/refresh` | Authenticated | Refresh access token |

### **Products (`app/routers/products.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/products` | Public | List products (with pagination, search, category/price filters, sorting) |
| `GET` | `/api/v1/products/categories` | Public | Retrieve distinct product categories |
| `GET` | `/api/v1/products/featured` | Public | Fetch top-rated featured products |
| `GET` | `/api/v1/products/search/suggestions` | Public | Get auto-complete search suggestions |
| `GET` | `/api/v1/products/{id}` | Public | Get detailed product information |

### **Cart (`app/routers/cart.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/cart` | Authenticated | Retrieve user's cart with calculated subtotal, tax & shipping |
| `POST` | `/api/v1/cart/add` | Authenticated | Add product to cart or increment quantity |
| `PUT` | `/api/v1/cart/items/{product_id}` | Authenticated | Update quantity of a cart item |
| `DELETE` | `/api/v1/cart/items/{product_id}` | Authenticated | Remove specific item from cart |
| `DELETE` | `/api/v1/cart` | Authenticated | Clear all items from user's cart |

### **Favorites (`app/routers/favorites.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/favorites` | Authenticated | List all favorited products for user |
| `POST` | `/api/v1/favorites/{product_id}` | Authenticated | Add product to favorites |
| `DELETE` | `/api/v1/favorites/{product_id}` | Authenticated | Remove product from favorites |
| `GET` | `/api/v1/favorites/check/{product_id}` | Authenticated | Check if product is currently favorited |

### **Orders (`app/routers/orders.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/orders` | Authenticated | Create order from cart items (clears cart server-side) |
| `GET` | `/api/v1/orders` | Authenticated | List user's order history |
| `GET` | `/api/v1/orders/payment-config` | Public | Return Razorpay configuration status & public key ID |
| `GET` | `/api/v1/orders/{id}` | Authenticated | Get order details (owner only) |
| `POST` | `/api/v1/orders/{id}/razorpay` | Authenticated | Create Razorpay order (returns 503 if unconfigured) |
| `POST` | `/api/v1/orders/verify-payment` | Authenticated | Cryptographically verify Razorpay signature & update status |

### **Admin (`app/routers/admin.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/admin/stats` | Admin Only | Get store dashboard statistics |
| `GET` | `/api/v1/admin/products` | Admin Only | List all products for management |
| `POST` | `/api/v1/admin/products` | Admin Only | Create a new product |
| `PUT` | `/api/v1/admin/products/{id}` | Admin Only | Update product details |
| `DELETE` | `/api/v1/admin/products/{id}` | Admin Only | Delete a product from inventory |
| `GET` | `/api/v1/admin/orders` | Admin Only | List all customer orders |
| `GET` | `/api/v1/admin/orders/{id}` | Admin Only | Get detailed order view |
| `PUT` | `/api/v1/admin/orders/{id}` | Admin Only | Update order fulfillment status |

### **Upload (`app/routers/upload.py`)**
| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/upload/image` | Authenticated | Upload product image to Cloudinary (or local fallback) |
| `GET` | `/api/v1/upload/image/{filename}` | Public | Serve locally uploaded image file (fallback mode) |

---

## ⚙️ **Environment Variables**

Backend environment variables are defined in `backend/.env` (based on `env.example`).

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:<your_password>@localhost:5432/ecommerce

# JWT Authentication
SECRET_KEY=your-super-secret-jwt-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Server Settings
HOST=0.0.0.0
PORT=8000
DEBUG=True
ENVIRONMENT=development

# CORS Settings (comma-separated allowed origins)
CORS_ORIGINS=http://localhost:3000,http://localhost:5030

# Cloudinary Integration (Product Image Uploads)
CLOUDINARY_CLOUD_NAME=your_cloudinary_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret

# Razorpay Integration (Optional Payments)
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=
```

> ⚠️ **Security Note**: Never commit actual `.env` files containing real API secrets to source control.

---

## 🚀 **Local Development Setup**

### **1. Prerequisites**
- **Python 3.10+**
- **Node.js v16+ & npm**
- **PostgreSQL** running locally on port `5432`

---

### **2. Database Setup**
Create the `ecommerce` database in PostgreSQL:
```sql
CREATE DATABASE ecommerce;
```
*(Default credentials expected by `.env`: user `postgres`, password `<your_password>` as configured in `DATABASE_URL`)*.

---

### **3. Start FastAPI Backend**
Open Windows Command Prompt (CMD):
```cmd
cd /d D:\E-commerce-Store\backend
venv\Scripts\activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
*The application automatically runs `init_db()` on startup to create tables and seed default products and user accounts.*

**Demo seed accounts for local development (seeded on first backend launch):**
- **Admin**: `admin@ecommerce.com` / `admin123`
- **Customer**: `test@example.com` / `password`

> 💡 **Note**: These credentials are intended strictly for local development/demo use.

---

### **4. Start Customer Frontend**
Open a second Command Prompt (CMD) window:
```cmd
cd /d D:\E-commerce-Store\frontend
set PORT=3000
set BROWSER=none
npm start
```
*Accessible at [http://localhost:3000](http://localhost:3000).*

---

### **5. Start Admin Frontend**
Open a third Command Prompt (CMD) window:
```cmd
cd /d D:\E-commerce-Store\admin-frontend
set PORT=5030
set BROWSER=none
npm start
```
*Accessible at [http://localhost:5030](http://localhost:5030).*

---

## 🧪 **Testing & Verification**

### **1. Health Check**
```cmd
curl http://localhost:8000/health
```

### **2. Integration Verification Coverage**
End-to-end API workflows can be verified using standard HTTP tools or test scripts:
- **Authentication**: Signup, Login, and JWT Token validation (`/api/v1/auth/me`).
- **RBAC**: Confirm customer tokens receive HTTP 403 on `/api/v1/admin/stats`.
- **Products & Categories**: Pagination, search, category listing, price filters.
- **Cart & Favorites**: Addition, quantity update, deletion, and uniqueness enforcement in PostgreSQL.
- **Orders**: Cart-to-order transaction execution and order history retrieval.
- **Cloudinary Upload**: Media upload via `/api/v1/upload/image` and verifying image URL persistence in `Product.image_url`.
- **Razorpay Handling**: Confirming `/api/v1/orders/payment-config` returns `configured: false` and `/razorpay` returns HTTP 503 when credentials are empty.

---

## 🔒 **Security Implementation**

| Security Aspect | Implementation Detail | Status |
| :--- | :--- | :---: |
| **Password Security** | Passlib with `bcrypt` password hashing | ✅ |
| **Authentication** | Cryptographically signed JWT tokens (`HS256`) | ✅ |
| **Authorization** | Server-enforced role check (`require_admin`) for Admin routes | ✅ |
| **Data Integrity** | Pydantic request and response validation | ✅ |
| **SQL Injection Prevention** | SQLAlchemy ORM parameterized queries | ✅ |
| **Payment Security** | Server-side HMAC-SHA256 Razorpay signature verification | ✅ |
| **Secret Management** | Backend-only environment variable isolation for Cloudinary & Razorpay secrets | ✅ |
| **CORS Control** | Explicit origin whitelisting (`http://localhost:3000`, `http://localhost:5030`) | ✅ |

---

## ⚠️ **Current Scope & Limitations**

- **Localhost Focus**: Built and configured primarily for local development and learning.
- **Database Migrations**: Database tables are managed via SQLAlchemy `create_all()`. Schema migrations (Alembic) are not currently configured.
- **Payment Gateway**: Razorpay integration requires valid API credentials in `.env` for live payment settlement; otherwise gracefully disabled with HTTP 503 responses.
- **Token Invalidation**: JWTs expire via the `exp` claim; server-side token revocation/blacklisting is not implemented.

---

## 👨‍💻 **Developer**

**Dhrithi H H**
- **GitHub**: [https://github.com/DhrithiHH](https://github.com/DhrithiHH)
- **LinkedIn**: [dhrithi-h-h-609b08291](https://www.linkedin.com/in/dhrithi-h-h-609b08291)

---

*Built with Python, FastAPI, React, SQLAlchemy, and PostgreSQL.*