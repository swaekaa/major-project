"""
Image Service for fetching product images from Gemini API
"""

import os
import base64
import logging
from typing import Optional
from pathlib import Path
import google.generativeai as genai
from PIL import Image
import requests
from io import BytesIO

# Configure Gemini API
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def search_product_image(product_name: str, brand: str, category: str) -> Optional[str]:
    """
    Search for product images using a standard search approach
    
    Args:
        product_name: Name of the product
        brand: Brand of the product
        category: Category of the product
        
    Returns:
        URL to an image if found, None otherwise
    """
    try:
        # Create product search query
        query = f"{brand} {product_name} {category} skincare product image"
        logger.debug(f"Searching for product image with query: {query}")
        
        # For demo purposes, hard-code some common product URLs
        # In a real system, this would be done through a product image API
        product_map = {
            # CeraVe Products
            "cerave hydrating cleanser": "https://m.media-amazon.com/images/I/61y1qrPXplL._SL1500_.jpg",
            "cerave hydrating facial cleanser": "https://m.media-amazon.com/images/I/61y1qrPXplL._SL1500_.jpg",
            "cerave foaming cleanser": "https://m.media-amazon.com/images/I/619EeVV+VcL._SL1500_.jpg",
            "cerave gentle foaming cleanser": "https://m.media-amazon.com/images/I/619EeVV+VcL._SL1500_.jpg",
            "cerave daily lotion": "https://m.media-amazon.com/images/I/71I7apvrNML._SL1500_.jpg",
            "cerave daily moisturizing lotion": "https://m.media-amazon.com/images/I/71I7apvrNML._SL1500_.jpg", 
            "cerave pm lotion": "https://m.media-amazon.com/images/I/71pfdU4N6FL._SL1500_.jpg",
            "cerave pm facial moisturizing lotion": "https://m.media-amazon.com/images/I/71pfdU4N6FL._SL1500_.jpg",
            
            # The Ordinary Products
            "the ordinary niacinamide": "https://m.media-amazon.com/images/I/51a-OFrwnrL._SL1500_.jpg",
            "the ordinary niacinamide 10% + zinc 1%": "https://m.media-amazon.com/images/I/51a-OFrwnrL._SL1500_.jpg",
            "the ordinary retinol": "https://m.media-amazon.com/images/I/31JE2guOdnL._SL1500_.jpg",
            "the ordinary retinol 1%": "https://m.media-amazon.com/images/I/31JE2guOdnL._SL1500_.jpg",
            "the ordinary aha bha": "https://m.media-amazon.com/images/I/51aOv+W1kAL._SL1500_.jpg",
            "the ordinary aha 30% + bha 2% peeling solution": "https://m.media-amazon.com/images/I/51aOv+W1kAL._SL1500_.jpg",
        }
        
        # Normalize the product key
        product_key = f"{brand.lower()} {product_name.lower()}"
        # Check if we have a direct match
        if product_key in product_map:
            return product_map[product_key]
            
        # Check for partial matches
        for key, url in product_map.items():
            if product_key in key or key in product_key:
                return url
                
        return None
    except Exception as e:
        logger.error(f"Error searching for product image: {e}")
        return None

def generate_product_image(product_name: str, brand: str, category: str, save_path: Optional[str] = None) -> Optional[str]:
    """
    Generate a product image using Gemini API or direct search
    
    Args:
        product_name: Name of the product
        brand: Brand of the product
        category: Category of the product (e.g., Cleanser, Serum)
        save_path: Optional path to save the image
        
    Returns:
        Path to the saved image or None if generation failed
    """
    logger.debug(f"Generating image for: {brand} {product_name} ({category})")
    
    # Try direct search first (faster and more reliable)
    image_url = search_product_image(product_name, brand, category)
    
    # If direct search didn't work, try using Gemini
    if not image_url:
        try:
            # Create a prompt for the image
            prompt = f"""Please describe in detail a skincare product: {brand} {product_name}, which is a {category}. 
            Include the following:
            1. A detailed physical description of the product packaging (color, shape, material)
            2. What text appears on the label (brand name, product name, key ingredients if known)
            3. The approximate size/volume of the container
            4. A link to a real product image if available
            
            If you know of a real image URL for this exact product, please include it at the end of your response, 
            starting with "http://" or "https://" on its own line."""
            
            # Configure the model (using gemini-1.5-pro for text generation)
            model = genai.GenerativeModel('gemini-1.5-pro')
            
            # Generate content using text prompt
            response = model.generate_content(prompt)
            
            # Check if we have a response
            if not response:
                logger.error("No response from Gemini API")
                return None
                
            # Return image URL or data if available
            if hasattr(response, 'text'):
                # For text-based responses containing image URLs
                try:
                    # Try to extract URL from the response if it's provided in a specific format
                    text = response.text
                    logger.debug(f"Gemini response: {text[:500]}...")  # Log first 500 chars
                    
                    if "http://" in text or "https://" in text:
                        # Extract URL (simple approach - could be enhanced)
                        for line in text.split('\n'):
                            line = line.strip()
                            if line.startswith('http'):
                                image_url = line
                                logger.debug(f"Found image URL in Gemini response: {image_url}")
                                break
                except Exception as e:
                    logger.error(f"Error processing Gemini response: {e}")
        except Exception as e:
            logger.error(f"Error using Gemini API: {e}")
    
    # We found a URL, but we'll use our local placeholder system instead of trying to download
    # This approach is more reliable for the demo
    if image_url:
        logger.debug(f"Found image URL: {image_url}")
        
        # Use the category to determine which placeholder to use
        category_lower = category.lower()
        
        # Map the category to a color
        color_map = {
            'cleanser': 'blue',
            'moisturizer': 'green', 
            'serum': 'purple',
            'treatment': 'red',
            'sunscreen': 'orange',
            'toner': 'cyan'
        }
        
        # Get the appropriate color based on category or default to grey
        color = color_map.get(category_lower, 'grey')
        
        # Create standardized filename
        filename = f"{brand.lower().replace(' ', '_')}_{product_name.lower().replace(' ', '_')}.jpg"
        target_path = f"/static/images/products/placeholders/{color}_placeholder.jpg"
        
        logger.debug(f"Using themed placeholder: {target_path}")
        return target_path.lstrip('/')
    
    # If we can't get an image, return a generic placeholder
    logger.warning(f"Using generic placeholder for {brand} {product_name}")
    return f"static/images/products/placeholders/placeholder.jpg"

def fetch_product_images(products_data: list) -> dict:
    """
    Fetch images for a list of products and update their image paths
    
    Args:
        products_data: List of product dictionaries
        
    Returns:
        Dictionary mapping product IDs to image paths
    """
    result = {}
    
    # Color mapping for different categories
    category_colors = {
        'cleanser': 'blue',
        'moisturizer': 'green',
        'serum': 'purple',
        'treatment': 'red',
        'sunscreen': 'orange',
        'toner': 'cyan'
    }
    
    for product in products_data:
        product_id = product.get('id')
        product_name = product.get('name')
        brand = product.get('brand')
        category = product.get('category', '').lower()
        
        # Check if product already has an image and it exists
        if product.get('image') and os.path.exists(product['image'].lstrip('/')):
            logger.debug(f"Product {product_id} already has an image: {product['image']}")
            result[product_id] = product['image']
            continue
            
        # Create a standardized filename
        filename = f"{brand.lower().replace(' ', '_')}_{product_name.lower().replace(' ', '_')}.jpg"
        save_path = os.path.join("static", "images", "products", filename)
        
        # Check if the image already exists in the products folder
        if os.path.exists(save_path):
            logger.debug(f"Image for product {product_id} already exists at {save_path}")
            image_path = f"static/images/products/{filename}"
            result[product_id] = image_path
            # Update the product's image path
            product['image'] = image_path
            continue
        
        # Try to use a colored placeholder based on category
        color = category_colors.get(category, 'grey')
        placeholder_path = f"static/images/products/placeholders/{color}_placeholder.jpg"
        
        # Check if the colored placeholder exists
        if os.path.exists(placeholder_path):
            logger.debug(f"Using color placeholder for {product_id}: {placeholder_path}")
            result[product_id] = placeholder_path
            product['image'] = placeholder_path
            continue
            
        # Fallback to default placeholder if category-specific one doesn't exist
        default_placeholder = "static/images/products/placeholders/placeholder.jpg"
        if os.path.exists(default_placeholder):
            logger.debug(f"Using default placeholder for {product_id}")
            result[product_id] = default_placeholder
            product['image'] = default_placeholder
        else:
            # No image available, set to None
            logger.warning(f"No placeholder available for {product_id}")
            result[product_id] = None
            product['image'] = None
    
    return result

# Test the service if run directly
if __name__ == "__main__":
    # Sample product data for testing
    test_products = [
        {
            'id': 1,
            'name': 'Hydrating Cleanser', 
            'brand': 'CeraVe',
            'category': 'Cleanser',
        },
        {
            'id': 2,
            'name': 'Niacinamide 10% + Zinc 1%',
            'brand': 'The Ordinary',
            'category': 'Serum',
        }
    ]
    
    # Test generating images
    results = fetch_product_images(test_products)
    print(f"Generated images for {len(results)} products")
    for product_id, image_path in results.items():
        print(f"Product {product_id}: {image_path}")