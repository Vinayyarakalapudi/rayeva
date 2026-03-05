"""Module 2: AI B2B Proposal Generator"""

import json
import logging
from typing import Dict, Any, List, Optional
from openai import OpenAI, APIError
from sqlalchemy.orm import Session
from database.models import B2BProposal, Product, AILog
from ai.prompts import get_proposal_generation_prompt
from config.settings import settings

logger = logging.getLogger(__name__)


class ProposalGenerator:
    """AI-powered B2B proposal generation system."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.AI_MODEL
    
    def generate_proposal(
        self,
        client_name: str,
        client_email: str,
        budget: float,
        db: Session,
        product_filter: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a B2B proposal based on client budget and preferences.
        
        Args:
            client_name: Client company name
            client_email: Client email
            budget: Budget limit in dollars
            db: Database session
            product_filter: Optional filter for products (e.g., {"sustainability": "vegan"})
            
        Returns:
            Structured proposal JSON
        """
        
        # Fetch available products from database
        products = self._get_product_catalog(db, product_filter)
        
        if not products:
            return {
                "success": False,
                "error": "No products available for proposal generation"
            }
        
        # Generate prompt
        prompt = get_proposal_generation_prompt(client_name, budget, products)
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a sustainable commerce B2B consultant. Always respond with valid JSON only. Ensure all numbers are accurate."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            # Extract and parse response
            ai_response_text = response.choices[0].message.content.strip()
            parsed_output = self._parse_json_response(ai_response_text)
            
            # Validate output
            validated_output = self._validate_proposal_output(parsed_output, budget)
            
            # Log AI call
            self._log_ai_call(
                db=db,
                module_name="proposal_generator",
                input_data={
                    "client_name": client_name,
                    "budget": budget,
                    "product_count": len(products)
                },
                prompt=prompt,
                ai_response=ai_response_text,
                parsed_output=validated_output,
                tokens_used=response.usage.total_tokens
            )
            
            return {
                "success": True,
                "data": validated_output
            }
        
        except APIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            self._log_ai_call(
                db=db,
                module_name="proposal_generator",
                input_data={"client_name": client_name, "budget": budget},
                prompt=prompt,
                ai_response="",
                parsed_output={},
                error=str(e)
            )
            return {
                "success": False,
                "error": f"AI API Error: {str(e)}"
            }
        
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error: {str(e)}")
            return {
                "success": False,
                "error": f"Invalid AI response format: {str(e)}"
            }
        
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }
    
    def create_and_save_proposal(
        self,
        client_name: str,
        client_email: str,
        budget: float,
        db: Session,
        product_filter: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate proposal and save to database.
        
        Args:
            client_name: Client name
            client_email: Client email
            budget: Budget limit
            db: Database session
            product_filter: Optional product filter
            
        Returns:
            Response with created proposal
        """
        
        # Generate proposal
        ai_result = self.generate_proposal(client_name, client_email, budget, db, product_filter)
        
        if not ai_result["success"]:
            return ai_result
        
        try:
            proposal_data = ai_result["data"]
            
            # Create proposal record
            proposal = B2BProposal(
                client_name=client_name,
                client_email=client_email,
                budget=budget,
                product_mix=proposal_data.get("product_mix", []),
                cost_breakdown=proposal_data.get("cost_breakdown", {}),
                total_cost=proposal_data.get("total_cost", 0),
                impact_summary=proposal_data.get("impact_summary", ""),
                status="draft"
            )
            
            db.add(proposal)
            db.commit()
            db.refresh(proposal)
            
            logger.info(f"B2B Proposal created for {client_name} (ID: {proposal.id})")
            
            return {
                "success": True,
                "data": {
                    "proposal_id": proposal.id,
                    "client_name": proposal.client_name,
                    "client_email": proposal.client_email,
                    "budget": proposal.budget,
                    "total_cost": proposal.total_cost,
                    "budget_remaining": budget - proposal.total_cost,
                    "product_mix": proposal.product_mix,
                    "cost_breakdown": proposal.cost_breakdown,
                    "impact_summary": proposal.impact_summary,
                    "status": proposal.status,
                    "created_at": proposal.created_at.isoformat()
                }
            }
        
        except Exception as e:
            db.rollback()
            logger.error(f"Database error: {str(e)}")
            return {
                "success": False,
                "error": f"Database error: {str(e)}"
            }
    
    def _get_product_catalog(
        self,
        db: Session,
        product_filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Fetch products from database for proposal generation."""
        
        query = db.query(Product).filter(Product.ai_processed == True)
        
        # Apply filters if provided
        if product_filter:
            if "sustainability" in product_filter:
                # Filter by sustainability attribute
                query = query.filter(
                    Product.sustainability_filters.contains([product_filter["sustainability"]])
                )
        
        products = query.limit(50).all()  # Limit to 50 products for API efficiency
        
        return [
            {
                "name": p.name,
                "price": p.price,
                "sku": p.sku,
                "primary_category": p.primary_category,
                "sub_category": p.sub_category,
                "sustainability_filters": p.sustainability_filters or []
            }
            for p in products
        ]
    
    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON from AI response."""
        
        # Remove markdown code blocks
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0]
        
        response_text = response_text.strip()
        return json.loads(response_text)
    
    def _validate_proposal_output(
        self,
        output: Dict[str, Any],
        budget: float
    ) -> Dict[str, Any]:
        """Validate and clean proposal output."""
        
        total_cost = output.get("total_cost", 0)
        
        # Validate cost is within budget
        if total_cost > budget:
            logger.warning(f"Proposal cost ${total_cost} exceeds budget ${budget}")
        
        validated = {
            "client_name": output.get("client_name", "Unknown"),
            "product_mix": output.get("product_mix", []),
            "cost_breakdown": output.get("cost_breakdown", {}),
            "total_cost": round(float(total_cost), 2),
            "budget_remaining": round(budget - float(total_cost), 2),
            "impact_summary": output.get("impact_summary", ""),
            "proposal_highlights": output.get("proposal_highlights", [])
        }
        
        return validated
    
    def _log_ai_call(
        self,
        db: Session,
        module_name: str,
        input_data: Dict[str, Any],
        prompt: str,
        ai_response: str,
        parsed_output: Dict[str, Any],
        tokens_used: Optional[int] = None,
        error: Optional[str] = None
    ):
        """Log AI API call for auditing."""
        
        try:
            log_entry = AILog(
                module_name=module_name,
                input_data=input_data,
                prompt=prompt,
                ai_response=ai_response,
                parsed_output=parsed_output,
                tokens_used=tokens_used,
                error=error
            )
            db.add(log_entry)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to log AI call: {str(e)}")
            db.rollback()
