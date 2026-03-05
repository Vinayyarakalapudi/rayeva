"""Module 1: AI Auto-Category & Tag Generator"""

import json
import logging
from typing import Dict, Any, Optional, List
from openai import OpenAI, APIError
from sqlalchemy.orm import Session
from database.models import Product, AILog
from ai.prompts import get_category_generation_prompt
from config.settings import settings

logger = logging.getLogger(__name__)


class CategoryGenerator:
    """AI-powered product categorization and tagging system."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.AI_MODEL
    
    def generate_categories(
        self,
        product_name: str,
        description: str,
        db: Session
    ) -> Dict[str, Any]:
        """
        Generate category, tags, and sustainability filters for a product.
        
        Args:
            product_name: Name of the product
            description: Product description
            db: Database session for logging
            
        Returns:
            Structured JSON with categories, tags, and filters
        """
        
        prompt = get_category_generation_prompt(product_name, description)
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert in e-commerce product categorization. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            # Extract and parse response
            ai_response_text = response.choices[0].message.content.strip()
            
            # Parse JSON
            parsed_output = self._parse_json_response(ai_response_text)
            
            # Validate output structure
            validated_output = self._validate_category_output(parsed_output)
            
            # Log to database
            self._log_ai_call(
                db=db,
                module_name="category_generator",
                input_data={"product_name": product_name, "description": description},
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
                module_name="category_generator",
                input_data={"product_name": product_name, "description": description},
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
    
    def process_and_save(
        self,
        sku: str,
        product_name: str,
        description: str,
        price: float,
        db: Session
    ) -> Dict[str, Any]:
        """
        Generate categories and save to database in one operation.
        
        Args:
            sku: Product SKU
            product_name: Product name
            description: Product description
            price: Product price
            db: Database session
            
        Returns:
            Response with saved product or error
        """
        
        # Check if product already exists
        existing = db.query(Product).filter(Product.sku == sku).first()
        if existing:
            return {
                "success": False,
                "error": f"Product with SKU {sku} already exists"
            }
        
        # Generate AI categories
        ai_result = self.generate_categories(product_name, description, db)
        
        if not ai_result["success"]:
            return ai_result
        
        try:
            # Create and save product
            product = Product(
                sku=sku,
                name=product_name,
                description=description,
                price=price,
                primary_category=ai_result["data"].get("primary_category"),
                sub_category=ai_result["data"].get("sub_category"),
                seo_tags=ai_result["data"].get("seo_tags", []),
                sustainability_filters=ai_result["data"].get("sustainability_filters", []),
                ai_processed=True
            )
            
            db.add(product)
            db.commit()
            db.refresh(product)
            
            logger.info(f"Product {sku} saved with AI-generated categories")
            
            return {
                "success": True,
                "data": {
                    "product_id": product.id,
                    "sku": product.sku,
                    "name": product.name,
                    "price": product.price,
                    "primary_category": product.primary_category,
                    "sub_category": product.sub_category,
                    "seo_tags": product.seo_tags,
                    "sustainability_filters": product.sustainability_filters
                }
            }
        
        except Exception as e:
            db.rollback()
            logger.error(f"Database error: {str(e)}")
            return {
                "success": False,
                "error": f"Database error: {str(e)}"
            }
    
    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON from AI response, handling markdown code blocks."""
        
        # Remove markdown code blocks if present
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0]
        
        response_text = response_text.strip()
        return json.loads(response_text)
    
    def _validate_category_output(self, output: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean category output."""
        
        # Ensure all required fields exist
        validated = {
            "primary_category": output.get("primary_category", "Uncategorized"),
            "sub_category": output.get("sub_category", "General"),
            "seo_tags": output.get("seo_tags", []),
            "sustainability_filters": output.get("sustainability_filters", []),
            "reasoning": output.get("reasoning", "")
        }
        
        # Ensure seo_tags is a list with 5-10 items
        if not isinstance(validated["seo_tags"], list):
            validated["seo_tags"] = [str(validated["seo_tags"])]
        
        validated["seo_tags"] = validated["seo_tags"][:10]  # Max 10
        
        if len(validated["seo_tags"]) < 5:
            # Pad with generic tags if needed
            validated["seo_tags"].extend(["sustainable", "eco-friendly", "quality", "reliable"][:5-len(validated["seo_tags"])])
        
        # Ensure sustainability_filters is a list
        if not isinstance(validated["sustainability_filters"], list):
            validated["sustainability_filters"] = []
        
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
        """Log AI API call for auditing and improvement."""
        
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
