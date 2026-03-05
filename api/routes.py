"""FastAPI routes for Rayeva modules."""

import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database.db import get_db
from ai.category_generator import CategoryGenerator
from ai.proposal_generator import ProposalGenerator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["rayeva"])


# ============================================================================
# Pydantic Schemas
# ============================================================================

class ProductInput(BaseModel):
    """Input schema for product categorization."""
    sku: str
    name: str
    description: str
    price: float


class ProposalInput(BaseModel):
    """Input schema for B2B proposal generation."""
    client_name: str
    client_email: str
    budget: float
    product_filter: Optional[dict] = None


# ============================================================================
# Module 1: Category Generator Endpoints
# ============================================================================

@router.post("/category/generate")
async def generate_categories(
    product: ProductInput,
    db: Session = Depends(get_db)
):
    """
    Generate and assign categories, tags, and sustainability filters to a product.
    
    **Request Example:**
    ```json
    {
        "sku": "PROD-001",
        "name": "Bamboo Coffee Mug",
        "description": "Eco-friendly bamboo coffee mug with non-toxic coating",
        "price": 14.99
    }
    ```
    
    **Response:**
    ```json
    {
        "success": true,
        "data": {
            "product_id": 1,
            "sku": "PROD-001",
            "name": "Bamboo Coffee Mug",
            "primary_category": "Home & Garden",
            "sub_category": "Kitchen & Dining",
            "seo_tags": ["bamboo", "coffee-mug", "eco-friendly", "sustainable", "reusable"],
            "sustainability_filters": ["plastic-free", "eco-friendly", "sustainable-sourcing"]
        }
    }
    ```
    """
    
    try:
        generator = CategoryGenerator()
        result = generator.process_and_save(
            sku=product.sku,
            product_name=product.name,
            description=product.description,
            price=product.price,
            db=db
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Unknown error")
            )
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_categories: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/category/batch")
async def batch_categorize(
    products: list[ProductInput],
    db: Session = Depends(get_db)
):
    """
    Batch process multiple products for categorization.
    
    **Request Example:**
    ```json
    [
        {
            "sku": "PROD-001",
            "name": "Bamboo Mug",
            "description": "Eco-friendly bamboo mug",
            "price": 14.99
        },
        {
            "sku": "PROD-002",
            "name": "Organic Cotton T-Shirt",
            "description": "100% organic cotton t-shirt",
            "price": 24.99
        }
    ]
    ```
    """
    
    results = []
    generator = CategoryGenerator()
    
    for product in products:
        result = generator.process_and_save(
            sku=product.sku,
            product_name=product.name,
            description=product.description,
            price=product.price,
            db=db
        )
        results.append({
            "sku": product.sku,
            "status": "success" if result["success"] else "failed",
            "data": result.get("data", result.get("error"))
        })
    
    return {
        "total": len(products),
        "successful": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "failed"),
        "results": results
    }


# ============================================================================
# Module 2: B2B Proposal Generator Endpoints
# ============================================================================

@router.post("/proposal/generate")
async def generate_proposal(
    proposal_req: ProposalInput,
    db: Session = Depends(get_db)
):
    """
    Generate a B2B proposal with product mix and impact summary.
    
    **Request Example:**
    ```json
    {
        "client_name": "EcoRetail Inc",
        "client_email": "buyer@ecoretail.com",
        "budget": 5000,
        "product_filter": null
    }
    ```
    
    **Response:**
    ```json
    {
        "success": true,
        "data": {
            "proposal_id": 1,
            "client_name": "EcoRetail Inc",
            "budget": 5000,
            "total_cost": 4850.50,
            "budget_remaining": 149.50,
            "product_mix": [
                {
                    "name": "Bamboo Coffee Mug",
                    "price": 14.99,
                    "quantity": 100,
                    "subtotal": 1499.00
                }
            ],
            "impact_summary": "This product mix eliminates 150kg of plastic waste and supports fair-trade communities...",
            "status": "draft"
        }
    }
    ```
    """
    
    try:
        generator = ProposalGenerator()
        result = generator.create_and_save_proposal(
            client_name=proposal_req.client_name,
            client_email=proposal_req.client_email,
            budget=proposal_req.budget,
            db=db,
            product_filter=proposal_req.product_filter
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Unknown error")
            )
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_proposal: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/proposal/{proposal_id}")
async def get_proposal(proposal_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a previously generated proposal.
    
    **Response:**
    ```json
    {
        "proposal_id": 1,
        "client_name": "EcoRetail Inc",
        ...
    }
    ```
    """
    
    from database.models import B2BProposal
    
    proposal = db.query(B2BProposal).filter(B2BProposal.id == proposal_id).first()
    
    if not proposal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proposal not found"
        )
    
    return {
        "proposal_id": proposal.id,
        "client_name": proposal.client_name,
        "client_email": proposal.client_email,
        "budget": proposal.budget,
        "total_cost": proposal.total_cost,
        "product_mix": proposal.product_mix,
        "cost_breakdown": proposal.cost_breakdown,
        "impact_summary": proposal.impact_summary,
        "status": proposal.status,
        "created_at": proposal.created_at.isoformat()
    }


# ============================================================================
# Health Check
# ============================================================================

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Rayeva AI Systems"
    }


@router.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Rayeva AI Systems",
        "version": "1.0.0",
        "description": "AI-powered sustainable commerce platform",
        "modules": {
            "module_1": "Auto-Category & Tag Generator",
            "module_2": "B2B Proposal Generator",
            "module_3": "Impact Reporting (Architecture provided)",
            "module_4": "WhatsApp Support Bot (Architecture provided)"
        },
        "endpoints": {
            "categories": "/api/v1/category/generate",
            "batch_categories": "/api/v1/category/batch",
            "proposals": "/api/v1/proposal/generate",
            "health": "/api/v1/health"
        }
    }
