"""Seed demo data into the Postgres database used by MCP tools."""

import os
import random
from datetime import datetime, timedelta

import psycopg
from dotenv import load_dotenv


# Load .env so DATABASE_URL is available
_env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(_env_path)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5433/ecommerce",
)

# ============== SUPER ADMIN CREDENTIALS ==============
SUPER_ADMIN_EMAIL = "admin@hyperverge.co"
SUPER_ADMIN_PASSWORD = "admin123"
SUPER_ADMIN_FIRST_NAME = "Super"
SUPER_ADMIN_LAST_NAME = "Admin"


# ============== SAMPLE DATA FOR GENERATION ==============
FIRST_NAMES = [
    "Jane", "Robert", "Cameron", "Arlene", "Wade", "John", "Emma", "Michael",
    "Sarah", "David", "Olivia", "James", "Sophia", "William", "Isabella",
    "Benjamin", "Mia", "Lucas", "Charlotte", "Henry", "Amelia", "Alexander",
    "Harper", "Sebastian", "Evelyn", "Jack", "Abigail", "Aiden", "Emily", "Owen",
    "Elizabeth", "Samuel", "Sofia", "Ryan", "Avery", "Nathan", "Ella", "Caleb",
    "Scarlett", "Christian", "Grace", "Dylan", "Chloe", "Isaac", "Victoria",
    "Ethan", "Riley", "Jayden", "Aria", "Liam", "Lily", "Noah", "Aurora",
    "Cody", "Esther", "Alex"
]

LAST_NAMES = [
    "Cooper", "Fox", "Williamson", "McCoy", "Warren", "Smith", "Johnson",
    "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez",
    "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez",
    "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis",
    "Robinson", "Walker", "Young", "Allen", "King", "Wright", "Scott",
    "Torres", "Nguyen", "Hill", "Flores", "Green", "Adams", "Nelson",
    "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts",
    "Chen", "Fisher", "Howard", "Doe"
]

EMAIL_DOMAINS = ["gmail.com", "outlook.com", "company.co", "example.com", "yahoo.com", "hotmail.com"]

STATES = ["Texas", "California", "New York", "Florida", "Illinois", "Pennsylvania", 
          "Ohio", "Georgia", "North Carolina", "Michigan", "New Jersey", "Virginia",
          "Washington", "Arizona", "Massachusetts", "Tennessee", "Indiana", "Missouri",
          "Maryland", "Wisconsin", "Colorado", "Minnesota", "South Carolina", "Alabama"]

CITIES = {
    "Texas": ["Houston", "Austin", "Dallas", "San Antonio"],
    "California": ["Los Angeles", "San Francisco", "San Diego", "San Jose"],
    "New York": ["New York City", "Buffalo", "Rochester", "Albany"],
    "Florida": ["Miami", "Orlando", "Tampa", "Jacksonville"],
    "Illinois": ["Chicago", "Aurora", "Naperville", "Joliet"],
}

SOURCES = ["organic", "paid_search", "social", "referral", "email", "direct"]

TAGS_POOL = ["high-value", "repeat-buyer", "newsletter", "vip", "at-risk", "new", 
             "holiday-shopper", "mobile-user", "desktop-user", "promotional"]

# Products with higher weights for popular items
PRODUCT_DATA = [
    ("Hyper Buds Pro", "Audio", 149.99, 500, 0.15),  # name, category, price, initial_stock, popularity_weight
    ("HyperPhone Pro 15", "Electronics", 999.99, 200, 0.12),
    ("HyperBook Air M2", "Electronics", 1299.99, 150, 0.08),
    ("Noise Buds Pro", "Audio", 79.99, 600, 0.10),
    ("HyperWatch Elite", "Wearables", 349.99, 300, 0.09),
    ("HyperPad Pro", "Electronics", 799.99, 180, 0.07),
    ("Hyper Watch Ultra", "Wearables", 599.99, 250, 0.06),
    ("SmartSpeaker Max", "Audio", 199.99, 400, 0.05),
    ("Gaming Mouse X1", "Accessories", 69.99, 800, 0.04),
    ("Mechanical Keyboard Pro", "Accessories", 129.99, 500, 0.04),
    ("USB-C Hub Ultra", "Accessories", 49.99, 1000, 0.03),
    ("Wireless Charger Pad", "Accessories", 39.99, 1200, 0.03),
    ("4K Webcam Pro", "Electronics", 149.99, 400, 0.03),
    ("Noise Cancelling Headphones", "Audio", 299.99, 350, 0.03),
    ("Portable SSD 1TB", "Storage", 129.99, 600, 0.02),
    ("Smart Display 10", "Electronics", 249.99, 300, 0.02),
    ("Fitness Tracker Band", "Wearables", 99.99, 700, 0.02),
    ("Smart Ring", "Wearables", 199.99, 400, 0.01),
    ("Bluetooth Speaker Mini", "Audio", 49.99, 900, 0.01),
    ("Laptop Stand Ergonomic", "Accessories", 59.99, 800, 0.01),
]

INSIGHT_DATA = [
    ("Positive Sales Spike", "Hyper Buds Pro sales are up 40% in North America.", "positive", "trending-up", "2m ago"),
    ("Inventory Warning", "Stock for 'Hyper Watch Ultra' is critically low (5 units).", "warning", "alert-triangle", "45m ago"),
    ("New Customer Milestone", "You've reached 12,000+ total customers this month!", "positive", "users", "1h ago"),
    ("Segment Alert", "Your 'High-Value Customers' segment grew by 15% this week.", "positive", "users-plus", "2h ago"),
    ("Flow Performance", "Welcome Series flow has 45% open rate this month.", "positive", "mail", "3h ago"),
    ("Low Stock Alert", "HyperPhone Pro 15 stock is running low (5 units remaining).", "warning", "alert-circle", "3h ago"),
]


def generate_email(first_name: str, last_name: str) -> str:
    domain = random.choice(EMAIL_DOMAINS)
    formats = [
        f"{first_name.lower()}.{last_name.lower()}@{domain}",
        f"{first_name.lower()[0]}.{last_name.lower()}@{domain}",
        f"{first_name.lower()}{last_name.lower()[0]}@{domain}",
        f"{first_name.lower()}_{last_name.lower()}@{domain}",
    ]
    return random.choice(formats)


def generate_phone() -> str:
    return f"+1-{random.randint(200,999)}-{random.randint(200,999)}-{random.randint(1000,9999)}"


def generate_avatar_url(seed: int) -> str:
    return f"https://api.dicebear.com/7.x/avataaars/svg?seed={seed}"


def generate_sku(index: int) -> str:
    return f"SKU-{10000 + index}"


def generate_order_id(index: int) -> str:
    return f"HV-{1000 + index}"


def print_separator():
    print("=" * 60)


def get_connection() -> psycopg.Connection:
    return psycopg.connect(DATABASE_URL)


def ensure_schema(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                hashed_password TEXT NOT NULL,
                first_name TEXT,
                last_name TEXT,
                role TEXT,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT NOW()
            );
            CREATE TABLE IF NOT EXISTS customers (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                first_name TEXT,
                last_name TEXT,
                phone TEXT,
                avatar_url TEXT,
                address_line1 TEXT,
                city TEXT,
                state TEXT,
                country TEXT,
                zip_code TEXT,
                status TEXT,
                total_orders INTEGER DEFAULT 0,
                total_spend NUMERIC DEFAULT 0,
                lifetime_value NUMERIC DEFAULT 0,
                average_order_value NUMERIC DEFAULT 0,
                email_opt_in BOOLEAN DEFAULT TRUE,
                sms_opt_in BOOLEAN DEFAULT FALSE,
                source TEXT,
                tags TEXT[],
                created_at TIMESTAMP,
                first_order_date TIMESTAMP,
                last_order_date TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS products (
                id SERIAL PRIMARY KEY,
                name TEXT,
                sku TEXT UNIQUE,
                image_url TEXT,
                stock_level INTEGER,
                price NUMERIC,
                status TEXT,
                predicted_need TEXT,
                category TEXT
            );
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                order_id TEXT UNIQUE,
                customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
                date TIMESTAMP,
                status TEXT,
                total_amount NUMERIC,
                shipping_address TEXT
            );
            CREATE TABLE IF NOT EXISTS order_items (
                id SERIAL PRIMARY KEY,
                order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
                product_id INTEGER REFERENCES products(id),
                quantity INTEGER,
                price_at_purchase NUMERIC
            );
            CREATE TABLE IF NOT EXISTS segments (
                id SERIAL PRIMARY KEY,
                name TEXT,
                description TEXT,
                logic TEXT,
                customer_count INTEGER
            );
            CREATE TABLE IF NOT EXISTS segment_rules (
                id SERIAL PRIMARY KEY,
                segment_id INTEGER REFERENCES segments(id) ON DELETE CASCADE,
                field TEXT,
                operator TEXT,
                value TEXT
            );
            CREATE TABLE IF NOT EXISTS flows (
                id SERIAL PRIMARY KEY,
                name TEXT,
                description TEXT,
                trigger_type TEXT,
                status TEXT,
                total_sent INTEGER,
                total_opened INTEGER,
                total_clicked INTEGER
            );
            CREATE TABLE IF NOT EXISTS flow_steps (
                id SERIAL PRIMARY KEY,
                flow_id INTEGER REFERENCES flows(id) ON DELETE CASCADE,
                order_index INTEGER,
                step_type TEXT,
                subject TEXT,
                content TEXT,
                delay_days INTEGER,
                delay_hours INTEGER,
                sent_count INTEGER,
                open_count INTEGER,
                click_count INTEGER
            );
            CREATE TABLE IF NOT EXISTS insights (
                id SERIAL PRIMARY KEY,
                title TEXT,
                description TEXT,
                type TEXT,
                icon TEXT,
                time_ago TEXT
            );
            """
        )
    conn.commit()


def seed_database():
    conn = get_connection()

    try:
        print_separator()
        print("🚀 HYPERVERGE CDP - DATABASE SEEDING")
        print_separator()

        ensure_schema(conn)

        with conn.cursor() as cur:
            print("\n📌 Step 1: Creating Super Admin User...")
            cur.execute("SELECT id FROM users WHERE email = %s", (SUPER_ADMIN_EMAIL,))
            admin = cur.fetchone()

            if not admin:
                cur.execute(
                    """
                    INSERT INTO users (email, hashed_password, first_name, last_name, role, is_active)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        SUPER_ADMIN_EMAIL,
                        SUPER_ADMIN_PASSWORD,
                        SUPER_ADMIN_FIRST_NAME,
                        SUPER_ADMIN_LAST_NAME,
                        "SUPER_ADMIN",
                        True,
                    ),
                )
                conn.commit()
                print("   ✅ Super Admin created successfully!")
            else:
                print("   ⏭️  Super Admin already exists, skipping...")

            # Check if data exists
            cur.execute("SELECT COUNT(*) FROM customers")
            if cur.fetchone()[0] > 0:
                print("\n⏭️  CDP data already exists, skipping data seeding...")
                print_separator()
                print("\n🎉 DATABASE READY!")
                print_separator()
                print("\n📋 SUPER ADMIN CREDENTIALS:")
                print(f"   Email:    {SUPER_ADMIN_EMAIL}")
                print(f"   Password: {SUPER_ADMIN_PASSWORD}")
                print_separator()
                return

            print("\n📌 Step 2: Seeding CDP Demo Data...")
            print("   This may take a moment...\n")

            # Create products
            print("   📦 Creating 20 products...")
            products = []
            for i, (name, category, price, initial_stock, weight) in enumerate(PRODUCT_DATA):
                stock = initial_stock + random.randint(-50, 100)
                if stock <= 0:
                    status = "OUT_OF_STOCK"
                    predicted_need = "Order Now"
                    stock = 0
                elif stock < 50:
                    status = "LOW_STOCK"
                    predicted_need = f"Restock in {random.randint(2, 7)}d"
                else:
                    status = "IN_STOCK"
                    predicted_need = random.choice(["Healthy", "Steady"])

                cur.execute(
                    """
                    INSERT INTO products (name, sku, image_url, stock_level, price, status, predicted_need, category)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, price
                    """,
                    (
                        name,
                        generate_sku(i),
                        f"https://api.dicebear.com/7.x/shapes/svg?seed={name.replace(' ', '')}",
                        stock,
                        price,
                        status,
                        predicted_need,
                        category,
                    ),
                )
                product_id, product_price = cur.fetchone()
                products.append((product_id, product_price))
            conn.commit()
            print("   ✅ 20 products created")

            product_weights = [p[4] for p in PRODUCT_DATA]

            # Create customers
            print("   👥 Creating 150 customers...")
            customers = []
            used_emails = set()
            for i in range(150):
                first_name = random.choice(FIRST_NAMES)
                last_name = random.choice(LAST_NAMES)
                email = generate_email(first_name, last_name)
                attempt = 0
                while email in used_emails and attempt < 10:
                    email = generate_email(first_name, last_name)
                    attempt += 1
                if email in used_emails:
                    email = f"{first_name.lower()}{i}@{random.choice(EMAIL_DOMAINS)}"
                used_emails.add(email)

                status_weights = [("VIP", 0.10), ("ACTIVE", 0.35), ("REGULAR", 0.35), ("NEW", 0.15), ("CHURNED", 0.05)]
                status = random.choices([s[0] for s in status_weights], weights=[s[1] for s in status_weights])[0]
                state = random.choice(STATES)
                city = random.choice(CITIES.get(state, ["Metro City"]))
                created_days_ago = random.randint(1, 730)

                cur.execute(
                    """
                    INSERT INTO customers (
                        email, first_name, last_name, phone, avatar_url, address_line1, city, state,
                        country, zip_code, status, total_orders, total_spend, lifetime_value,
                        average_order_value, email_opt_in, sms_opt_in, source, tags, created_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, address_line1, city, state, zip_code
                    """,
                    (
                        email,
                        first_name,
                        last_name,
                        generate_phone() if random.random() > 0.3 else None,
                        generate_avatar_url(i),
                        f"{random.randint(100, 9999)} {random.choice(['Main St', 'Oak Ave', 'Park Blvd', 'Cedar Ln', 'Elm Dr'])}",
                        city,
                        state,
                        "USA",
                        f"{random.randint(10000, 99999)}",
                        status,
                        0,
                        0,
                        0,
                        0,
                        random.random() > 0.15,
                        random.random() > 0.7,
                        random.choice(SOURCES),
                        random.sample(TAGS_POOL, k=random.randint(0, 3)),
                        datetime.utcnow() - timedelta(days=created_days_ago),
                    ),
                )
                customer_id, address_line1, city, state, zip_code = cur.fetchone()
                customers.append((customer_id, address_line1, city, state, zip_code))
            conn.commit()
            print("   ✅ 150 customers created")

            # Create orders + items
            print("   🛒 Creating 1200 orders with items...")
            order_count = 0
            customer_order_counts = {c[0]: 0 for c in customers}
            customer_order_totals = {c[0]: 0.0 for c in customers}

            for _ in range(1200):
                customer_id, address_line1, city, state, zip_code = random.choice(customers)
                order_date = datetime.utcnow() - timedelta(
                    days=random.randint(0, 180),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                )
                days_old = (datetime.utcnow() - order_date).days
                if days_old > 14:
                    status_opts = [("Delivered", 0.7), ("Shipped", 0.2), ("Cancelled", 0.1)]
                elif days_old > 3:
                    status_opts = [("Shipped", 0.6), ("Delivered", 0.3), ("Pending", 0.1)]
                else:
                    status_opts = [("Pending", 0.5), ("Shipped", 0.4), ("Cancelled", 0.1)]
                status = random.choices([s[0] for s in status_opts], weights=[s[1] for s in status_opts])[0]

                cur.execute(
                    """
                    INSERT INTO orders (order_id, customer_id, date, status, total_amount, shipping_address)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        generate_order_id(order_count),
                        customer_id,
                        order_date,
                        status,
                        0,
                        f"{address_line1}, {city}, {state} {zip_code}",
                    ),
                )
                order_id = cur.fetchone()[0]

                num_items = random.randint(1, 4)
                order_total = 0.0
                selected_products = random.choices(products, weights=product_weights, k=num_items)
                for product_id, product_price in selected_products:
                    quantity = random.randint(1, 3)
                    item_price = float(product_price) * quantity
                    order_total += item_price
                    cur.execute(
                        """
                        INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (order_id, product_id, quantity, product_price),
                    )

                cur.execute(
                    "UPDATE orders SET total_amount = %s WHERE id = %s",
                    (round(order_total, 2), order_id),
                )

                customer_order_counts[customer_id] += 1
                customer_order_totals[customer_id] += order_total
                order_count += 1

                if order_count % 400 == 0:
                    print(f"      Created {order_count} orders...")
                    conn.commit()

            conn.commit()
            print(f"   ✅ {order_count} orders created")

            # Update customer metrics
            print("   📊 Updating customer metrics...")
            for customer_id in customer_order_counts:
                count = customer_order_counts[customer_id]
                total = customer_order_totals[customer_id]
                cur.execute(
                    """
                    UPDATE customers
                    SET total_orders = %s,
                        total_spend = %s,
                        lifetime_value = %s,
                        average_order_value = %s,
                        first_order_date = %s,
                        last_order_date = %s
                    WHERE id = %s
                    """,
                    (
                        count,
                        round(total, 2),
                        round(total * random.uniform(1.0, 1.3), 2),
                        round(total / max(count, 1), 2),
                        datetime.utcnow() - timedelta(days=random.randint(30, 365)),
                        datetime.utcnow() - timedelta(days=random.randint(0, 60)),
                        customer_id,
                    ),
                )
            conn.commit()
            print("   ✅ Customer metrics updated")

            # Segments
            print("   🎯 Creating 5 sample segments...")
            segments_data = [
                {
                    "name": "High-Value Customers",
                    "description": "Customers who have spent over $500",
                    "rules": [{"field": "total_spend", "operator": "greater_than", "value": "500"}],
                },
                {
                    "name": "Texas Customers",
                    "description": "All customers located in Texas",
                    "rules": [{"field": "state", "operator": "equals", "value": "Texas"}],
                },
                {
                    "name": "Gmail Users",
                    "description": "Customers with Gmail addresses",
                    "rules": [{"field": "email", "operator": "contains", "value": "gmail.com"}],
                },
                {
                    "name": "Recent Buyers",
                    "description": "Customers who ordered in the last 30 days",
                    "rules": [{"field": "last_order_date", "operator": "within_days", "value": "30"}],
                },
                {
                    "name": "VIP Segment",
                    "description": "VIP customers who opted in for emails",
                    "logic": "AND",
                    "rules": [
                        {"field": "status", "operator": "equals", "value": "VIP"},
                        {"field": "email_opt_in", "operator": "equals", "value": "true"},
                    ],
                },
            ]
            for seg_data in segments_data:
                cur.execute(
                    """
                    INSERT INTO segments (name, description, logic, customer_count)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        seg_data["name"],
                        seg_data["description"],
                        seg_data.get("logic", "AND"),
                        random.randint(10, 50),
                    ),
                )
                segment_id = cur.fetchone()[0]
                for rule_data in seg_data["rules"]:
                    cur.execute(
                        """
                        INSERT INTO segment_rules (segment_id, field, operator, value)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (
                            segment_id,
                            rule_data["field"],
                            rule_data["operator"],
                            rule_data["value"],
                        ),
                    )
            conn.commit()
            print("   ✅ 5 segments created")

            # Flows and steps
            print("   📧 Creating 3 email marketing flows...")
            flows_data = [
                {
                    "name": "Welcome Series",
                    "description": "Onboarding email sequence for new subscribers",
                    "trigger_type": "segment",
                    "status": "active",
                    "steps": [
                        {"order": 1, "subject": "Welcome to HyperVerge!", "delay_days": 0},
                        {"order": 2, "subject": "Getting Started Guide", "delay_days": 2},
                        {"order": 3, "subject": "Your First Purchase Discount", "delay_days": 5},
                    ],
                },
                {
                    "name": "Abandoned Cart Recovery",
                    "description": "Recover abandoned shopping carts",
                    "trigger_type": "event",
                    "status": "active",
                    "steps": [
                        {"order": 1, "subject": "You left something behind!", "delay_hours": 1},
                        {"order": 2, "subject": "Still thinking it over?", "delay_days": 1},
                        {"order": 3, "subject": "Last chance: 10% off your cart", "delay_days": 3},
                    ],
                },
                {
                    "name": "Re-engagement Campaign",
                    "description": "Win back inactive customers",
                    "trigger_type": "segment",
                    "status": "paused",
                    "steps": [
                        {"order": 1, "subject": "We miss you!", "delay_days": 0},
                        {"order": 2, "subject": "Here's what you've been missing", "delay_days": 7},
                        {"order": 3, "subject": "Special offer just for you", "delay_days": 14},
                    ],
                },
            ]
            for flow_data in flows_data:
                cur.execute(
                    """
                    INSERT INTO flows (name, description, trigger_type, status, total_sent, total_opened, total_clicked)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        flow_data["name"],
                        flow_data["description"],
                        flow_data["trigger_type"],
                        flow_data["status"],
                        random.randint(100, 5000),
                        random.randint(30, 2000),
                        random.randint(10, 500),
                    ),
                )
                flow_id = cur.fetchone()[0]
                for step_data in flow_data["steps"]:
                    cur.execute(
                        """
                        INSERT INTO flow_steps (flow_id, order_index, step_type, subject, content, delay_days, delay_hours, sent_count, open_count, click_count)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            flow_id,
                            step_data["order"],
                            "email",
                            step_data["subject"],
                            f"<p>Email content for: {step_data['subject']}</p>",
                            step_data.get("delay_days", 0),
                            step_data.get("delay_hours", 0),
                            random.randint(100, 2000),
                            random.randint(30, 800),
                            random.randint(10, 200),
                        ),
                    )
            conn.commit()
            print("   ✅ 3 flows created (with 9 email steps)")

            # Insights
            print("   💡 Creating 6 dashboard insights...")
            for title, description, insight_type, icon, time_ago in INSIGHT_DATA:
                cur.execute(
                    """
                    INSERT INTO insights (title, description, type, icon, time_ago)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (title, description, insight_type, icon, time_ago),
                )
            conn.commit()
            print("   ✅ 6 insights created")

        # Final summary
        print_separator()
        print("\n🎉 DATABASE SEEDING COMPLETE!")
        print_separator()
        print("\n📊 DATA SUMMARY:")
        print("   • Super Admin:  1 user")
        print("   • Products:     20 items")
        print("   • Customers:    150 records")
        print(f"   • Orders:       {order_count} transactions")
        print("   • Segments:     5 customer segments")
        print("   • Flows:        3 email flows (9 steps)")
        print("   • Insights:     6 dashboard insights")
        print_separator()
        print("\n📋 SUPER ADMIN CREDENTIALS:")
        print(f"   Email:    {SUPER_ADMIN_EMAIL}")
        print(f"   Password: {SUPER_ADMIN_PASSWORD}")
        print_separator()
        print("\n✨ Your CDP platform is ready to use!")
        print_separator()

    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    seed_database()