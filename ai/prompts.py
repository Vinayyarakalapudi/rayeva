"""AI prompts for different modules."""

PREDEFINED_CATEGORIES = [
    "Electronics",
    "Fashion & Apparel",
    "Home & Garden",
    "Food & Beverage",
    "Health & Beauty",
    "Sports & Outdoors",
    "Office & School",
    "Kids & Toys",
    "Books & Media",
    "Sustainable Living"
]

SUSTAINABILITY_FILTERS = [
    "plastic-free",
    "compostable",
    "vegan",
    "recycled",
    "organic",
    "fair-trade",
    "biodegradable",
    "eco-friendly",
    "zero-waste",
    "sustainable-sourcing"
]


def get_category_generation_prompt(product_name: str, description: str) -> str:
    """Generate prompt for auto-categorization."""
    categories_str = ", ".join(PREDEFINED_CATEGORIES)
    filters_str = ", ".join(SUSTAINABILITY_FILTERS)
    
    prompt = f"""You are an e-commerce categorization expert. Your task is to analyze a product and assign it to appropriate categories with sustainability insights.

PRODUCT INFORMATION:
Name: {product_name}
Description: {description}

AVAILABLE PRIMARY CATEGORIES:
{categories_str}

AVAILABLE SUSTAINABILITY FILTERS:
{filters_str}

IMPORTANT: Return ONLY valid JSON, no extra text or markdown.

Generate a JSON response with this EXACT structure (no variations):
{{
    "primary_category": "<ONE from the list above>",
    "sub_category": "<Specific sub-category as string>",
    "seo_tags": [<5-10 relevant SEO tags as strings>],
    "sustainability_filters": [<list of applicable sustainability filters from the list above>],
    "reasoning": "<Brief explanation of categorization>"
}}

Ensure JSON is valid and parseable. Use double quotes for all strings."""
    
    return prompt


def get_proposal_generation_prompt(
    client_name: str,
    budget: float,
    product_catalog: list
) -> str:
    """Generate prompt for B2B proposal generation."""
    
    products_str = "\n".join([
        f"- {p['name']} (${p['price']}) - Categories: {p.get('primary_category', 'N/A')} - "
        f"Sustainability: {', '.join(p.get('sustainability_filters', []))}"
        for p in product_catalog
    ])
    
    prompt = f"""You are a sustainable commerce B2B consultant. Create a compelling proposal for a wholesale customer.

CLIENT INFORMATION:
Name: {client_name}
Budget: ${budget}

AVAILABLE PRODUCTS:
{products_str}

IMPORTANT: Return ONLY valid JSON, no extra text or markdown.

Generate a strategic B2B proposal with this EXACT JSON structure:
{{
    "client_name": "{client_name}",
    "product_mix": [
        {{
            "name": "<product name>",
            "price": <unit price>,
            "quantity": <recommended quantity>,
            "subtotal": <price * quantity>
        }}
    ],
    "cost_breakdown": {{
        "<product_name>": {{"quantity": <qty>, "unit_price": <price>, "total": <total>}},
    }},
    "total_cost": <sum of all subtotals>,
    "budget_remaining": <budget - total_cost>,
    "impact_summary": "<2-3 sentences about sustainability impact of this product mix>",
    "proposal_highlights": [
        "<Highlight 1: Product mix benefit>",
        "<Highlight 2: Sustainability advantage>",
        "<Highlight 3: Cost benefit>"
    ]
}}

Constraints:
- Total cost must NOT exceed ${budget}
- Recommend 3-7 products
- Prioritize sustainable products
- Ensure mix is diverse and useful for the client
- All numbers must be accurate

Ensure JSON is valid."""
    
    return prompt
