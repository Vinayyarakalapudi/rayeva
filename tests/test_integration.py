"""
Integration tests and examples for Rayeva modules.
Run with: pytest tests/test_integration.py
"""

import json
from typing import Dict, Any


# ============================================================================
# Test Data & Fixtures
# ============================================================================

SAMPLE_PRODUCTS = [
    {
        "sku": "TEST-001",
        "name": "Bamboo Coffee Mug",
        "description": "Eco-friendly bamboo coffee mug with non-toxic coating, perfect for hot beverages",
        "price": 14.99
    },
    {
        "sku": "TEST-002",
        "name": "Organic Cotton T-Shirt",
        "description": "100% organic cotton t-shirt, fair-trade certified, comfortable and sustainable",
        "price": 24.99
    },
    {
        "sku": "TEST-003",
        "name": "Recycled Plastic Water Bottle",
        "description": "Durable water bottle made from 100% recycled plastic, BPA-free",
        "price": 18.99
    },
    {
        "sku": "TEST-004",
        "name": "Biodegradable Phone Case",
        "description": "Eco-friendly phone case made from compostable materials, protective design",
        "price": 22.99
    }
]

B2B_TEST_CLIENTS = [
    {
        "client_name": "EcoRetail Inc",
        "client_email": "buyer@ecoretail.com",
        "budget": 5000
    },
    {
        "client_name": "Green Shop Ltd",
        "client_email": "orders@greenshop.com",
        "budget": 3000
    },
    {
        "client_name": "Sustainable Living Co",
        "client_email": "procurement@sustainliving.com",
        "budget": 10000
    }
]


# ============================================================================
# Example Usage (Run Manually)
# ============================================================================

def example_module1_single_product():
    """
    Example: Categorize a single product
    
    Run:
        POST http://localhost:8000/api/v1/category/generate
        Content-Type: application/json
        
        {
            "sku": "TEST-001",
            "name": "Bamboo Coffee Mug",
            "description": "Eco-friendly bamboo coffee mug with non-toxic coating",
            "price": 14.99
        }
    """
    print("=" * 70)
    print("MODULE 1: Category Generation - Single Product")
    print("=" * 70)
    print("\nRequest:")
    print(json.dumps(SAMPLE_PRODUCTS[0], indent=2))
    print("\nExpected Response:")
    expected_response = {
        "success": True,
        "data": {
            "product_id": 1,
            "sku": "TEST-001",
            "name": "Bamboo Coffee Mug",
            "primary_category": "Home & Garden",
            "sub_category": "Kitchen & Dining",
            "seo_tags": ["bamboo", "coffee-mug", "eco-friendly", "sustainable", "reusable"],
            "sustainability_filters": ["plastic-free", "eco-friendly", "sustainable-sourcing"]
        }
    }
    print(json.dumps(expected_response, indent=2))


def example_module1_batch_processing():
    """
    Example: Process multiple products in batch
    
    Run:
        POST http://localhost:8000/api/v1/category/batch
        Content-Type: application/json
        
        [
            {...product 1...},
            {...product 2...},
            ...
        ]
    """
    print("\n" + "=" * 70)
    print("MODULE 1: Category Generation - Batch Processing")
    print("=" * 70)
    print("\nRequest (4 products):")
    print(f"[{len(SAMPLE_PRODUCTS)} products]")
    print("\nExpected Response:")
    expected_response = {
        "total": 4,
        "successful": 4,
        "failed": 0,
        "results": [
            {
                "sku": "TEST-001",
                "status": "success",
                "data": {
                    "product_id": 1,
                    "primary_category": "Home & Garden",
                    "sub_category": "Kitchen & Dining",
                    "seo_tags": ["bamboo", "coffee-mug", "eco-friendly", "sustainable", "reusable"],
                    "sustainability_filters": ["plastic-free", "eco-friendly"]
                }
            }
        ]
    }
    print(json.dumps(expected_response, indent=2))


def example_module2_proposal_generation():
    """
    Example: Generate B2B proposal
    
    Run:
        POST http://localhost:8000/api/v1/proposal/generate
        Content-Type: application/json
        
        {
            "client_name": "EcoRetail Inc",
            "client_email": "buyer@ecoretail.com",
            "budget": 5000
        }
    """
    print("\n" + "=" * 70)
    print("MODULE 2: B2B Proposal Generation")
    print("=" * 70)
    print("\nRequest:")
    print(json.dumps(B2B_TEST_CLIENTS[0], indent=2))
    print("\nExpected Response:")
    expected_response = {
        "success": True,
        "data": {
            "proposal_id": 1,
            "client_name": "EcoRetail Inc",
            "client_email": "buyer@ecoretail.com",
            "budget": 5000,
            "total_cost": 4850.50,
            "budget_remaining": 149.50,
            "product_mix": [
                {
                    "name": "Bamboo Coffee Mug",
                    "price": 14.99,
                    "quantity": 150,
                    "subtotal": 2248.50
                },
                {
                    "name": "Organic Cotton T-Shirt",
                    "price": 24.99,
                    "quantity": 100,
                    "subtotal": 2499.00
                }
            ],
            "cost_breakdown": {
                "Bamboo Coffee Mug": {
                    "quantity": 150,
                    "unit_price": 14.99,
                    "total": 2248.50
                },
                "Organic Cotton T-Shirt": {
                    "quantity": 100,
                    "unit_price": 24.99,
                    "total": 2499.00
                }
            },
            "impact_summary": "This product mix eliminates 180kg of plastic waste annually and supports fair-trade communities...",
            "proposal_highlights": [
                "Diverse product mix ensures broad customer appeal",
                "100% sustainable sourcing with documented impact",
                "Optimal cost efficiency within budget"
            ],
            "status": "draft"
        }
    }
    print(json.dumps(expected_response, indent=2))


def example_module3_impact_reporting():
    """
    Example: Impact Reporting Generator (Architecture Only)
    
    Proposed Endpoint:
        POST /api/v1/impact/generate/{order_id}
    """
    print("\n" + "=" * 70)
    print("MODULE 3: Impact Reporting Generator (Architecture)")
    print("=" * 70)
    print("\nProposed Endpoint:")
    print("POST /api/v1/impact/generate/ORD-12345")
    print("\nExpected Response:")
    expected_response = {
        "success": True,
        "data": {
            "order_id": "ORD-12345",
            "plastic_saved_grams": 250,
            "carbon_avoided_kg": 2.1,
            "local_sourcing_percentage": 60,
            "impact_statement": "Your purchase saved 250g of plastic waste and 2.1kg of CO2 emissions. 60% of your products come from local artisans, supporting sustainable livelihoods."
        }
    }
    print(json.dumps(expected_response, indent=2))
    print("\nImplementation Notes:")
    print("- Use ImpactCalculator for rule-based plastic/carbon estimation")
    print("- Optional: Use AIImpactNarrator for customer-friendly statements")
    print("- Store results with order in database")


def example_module4_whatsapp_bot():
    """
    Example: WhatsApp Support Bot (Architecture Only)
    
    Proposed Endpoint:
        POST /api/v1/whatsapp/webhook
    """
    print("\n" + "=" * 70)
    print("MODULE 4: WhatsApp Support Bot (Architecture)")
    print("=" * 70)
    print("\nProposed Webhook Endpoint:")
    print("POST /api/v1/whatsapp/webhook")
    print("\nExample Customer Message:")
    message_request = {
        "from": "+1234567890",
        "message": "What's the status of my order?",
        "timestamp": 1234567890
    }
    print(json.dumps(message_request, indent=2))
    print("\nBot Response:")
    bot_response = {
        "to": "+1234567890",
        "message": "Your order ORD-12345 is shipped and expected to arrive Feb 28. Thank you for your sustainable purchase!",
        "logged": True
    }
    print(json.dumps(bot_response, indent=2))
    print("\nBot Capabilities:")
    print("1. Order Status: Queries database for customer orders")
    print("2. Return Policy: Responds with canned response")
    print("3. Escalation Detection: Identifies refund/issue keywords")
    print("4. Human Handoff: Routes complex issues to support team")
    print("5. Conversation Logging: Stores all interactions for analysis")


def print_database_queries():
    """Sample SQL queries for monitoring and analysis."""
    print("\n" + "=" * 70)
    print("DATABASE ANALYSIS QUERIES")
    print("=" * 70)
    
    queries = [
        ("View AI Cost Analysis (last 7 days)", """
            SELECT 
                module_name,
                COUNT(*) as total_calls,
                SUM(tokens_used) as total_tokens,
                ROUND(SUM(tokens_used) * 0.0005 / 1000, 2) as estimated_cost
            FROM ai_logs
            WHERE created_at > datetime('now', '-7 days')
            GROUP BY module_name;
        """),
        
        ("View AI Error Log", """
            SELECT 
                module_name,
                error,
                created_at
            FROM ai_logs
            WHERE error IS NOT NULL
            ORDER BY created_at DESC
            LIMIT 20;
        """),
        
        ("View All Categorized Products", """
            SELECT 
                sku, name, price,
                primary_category,
                sub_category,
                sustainability_filters,
                created_at
            FROM products
            WHERE ai_processed = 1
            ORDER BY created_at DESC;
        """),
        
        ("View B2B Proposals with Status", """
            SELECT 
                id,
                client_name,
                budget,
                total_cost,
                status,
                created_at
            FROM b2b_proposals
            ORDER BY created_at DESC;
        """),
    ]
    
    for title, query in queries:
        print(f"\n{title}:")
        print(query.strip())


if __name__ == "__main__":
    # Print all examples
    example_module1_single_product()
    example_module1_batch_processing()
    example_module2_proposal_generation()
    example_module3_impact_reporting()
    example_module4_whatsapp_bot()
    print_database_queries()
    
    print("\n" + "=" * 70)
    print("GETTING STARTED")
    print("=" * 70)
    print("""
1. Setup Environment:
   - Copy .env.example to .env
   - Add your OpenAI API key

2. Install Dependencies:
   python -m venv venv
   venv\\Scripts\\activate
   pip install -r requirements.txt

3. Run Server:
   python main.py

4. Test APIs:
   - Swagger UI: http://localhost:8000/docs
   - Interactive testing in the documents above

5. Check Logs:
   - File: logs/rayeva.log
   - Database: SELECT * FROM ai_logs ORDER BY created_at DESC;
    """)
