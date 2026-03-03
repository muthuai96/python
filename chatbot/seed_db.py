import asyncio
import logging
from sqlalchemy import select
from faker import Faker
from app.database import async_session, init_db
from app.models import Department, Product, SPOC
from app.config import settings

logger = logging.getLogger(__name__)
fake = Faker()

# NPCI Departments data
DEPARTMENTS_DATA = [
    {
        "name": "Payments & Settlements",
        "description": "Handles payment processing, clearing, and settlement operations",
    },
    {
        "name": "Technology & Infrastructure",
        "description": "Manages technical systems, infrastructure, and platform development",
    },
    {
        "name": "Risk & Compliance",
        "description": "Ensures regulatory compliance and manages operational risks",
    },
    {
        "name": "Customer Support & Operations",
        "description": "Provides customer service and operational support",
    },
    {
        "name": "Product Innovation",
        "description": "Develops and launches innovative payment solutions",
    },
]

# Products per department (5 per department)
PRODUCTS_DATA = {
    "Payments & Settlements": [
        "RuPay Card Processing",
        "NEFT/RTGS Services",
        "Cheque Clearing System",
        "UPI Payment Gateway",
        "Cross-Border Payments",
    ],
    "Technology & Infrastructure": [
        "Core Banking Platform",
        "Data Analytics Engine",
        "Cloud Infrastructure",
        "Security & Encryption",
        "Network Management",
    ],
    "Risk & Compliance": [
        "Fraud Detection System",
        "AML Compliance",
        "Risk Assessment",
        "Regulatory Reporting",
        "Internal Audit",
    ],
    "Customer Support & Operations": [
        "Help Desk Services",
        "Merchant Onboarding",
        "Issue Resolution",
        "Operations Management",
        "Quality Assurance",
    ],
    "Product Innovation": [
        "Mobile Payment Solutions",
        "IoT Payments",
        "AI-Powered Services",
        "Open Banking",
        "Blockchain Integration",
    ],
}


async def seed_database():
    """Seed database with initial data"""
    logger.info("Starting database seeding...")

    try:
        await init_db()
        logger.info("Database tables initialized")

        async with async_session() as session:
            # Check if data already exists
            result = await session.execute(select(Department))
            if result.scalar_one_or_none():
                logger.info("Database already seeded, skipping...")
                return

            # Create departments
            departments_map = {}
            for dept_data in DEPARTMENTS_DATA:
                department = Department(
                    name=dept_data["name"],
                    description=dept_data["description"],
                    is_active=True,
                )
                session.add(department)
                await session.flush()
                departments_map[dept_data["name"]] = department
                logger.info(f"Created department: {dept_data['name']}")

            # Create products for each department
            for dept_name, products in PRODUCTS_DATA.items():
                department = departments_map[dept_name]
                for product_name in products:
                    product = Product(
                        department_id=department.id,
                        name=product_name,
                        description=f"{product_name} in {dept_name}",
                        is_active=True,
                    )
                    session.add(product)
                    await session.flush()
                    logger.info(f"Created product: {product_name}")

                    # Create SPOC for each product
                    # Ensure generated phone fits DB column (max 20 chars)
                    phone = fake.phone_number()
                    if phone and len(phone) > 20:
                        phone = phone[:20]

                    spoc = SPOC(
                        product_id=product.id,
                        name=fake.name(),
                        email=fake.email(),
                        phone=phone,
                        designation=fake.job(),
                        is_active=True,
                    )
                    session.add(spoc)
                    logger.info(f"Created SPOC for {product_name}")

            await session.commit()
            logger.info("Database seeding completed successfully")

    except Exception as e:
        logger.error(f"Error seeding database: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(seed_database())
