def get_all_products():
    """
    Get all available cosmetic products
    
    Returns:
        list: List of product dictionaries
    """
    # In a real application, this would fetch products from a database
    # Here we're using a static list of products for demonstration
    return ALL_PRODUCTS

def get_product_recommendations(analysis_results):
    """
    Get product recommendations based on skin analysis results
    
    Args:
        analysis_results: Dictionary containing skin analysis data
        
    Returns:
        dict: Categorized product recommendations
    """
    # Extract key information from analysis
    skin_type = analysis_results['skin_type']
    concerns = analysis_results['primary_concerns']
    
    # Filter products based on skin type and concerns
    recommended_products = {
        'cleansers': [],
        'moisturizers': [],
        'treatments': [],
        'sunscreens': []
    }
    
    # Find cleansers for this skin type
    for product in ALL_PRODUCTS:
        if product['category'] == 'Cleanser' and (skin_type.lower() in product['for_skin_type'].lower() or 'all' in product['for_skin_type'].lower()):
            recommended_products['cleansers'].append(product)
    
    # Find moisturizers for this skin type
    for product in ALL_PRODUCTS:
        if product['category'] == 'Moisturizer' and (skin_type.lower() in product['for_skin_type'].lower() or 'all' in product['for_skin_type'].lower()):
            recommended_products['moisturizers'].append(product)
    
    # Find treatment products for primary concerns
    for concern in concerns:
        for product in ALL_PRODUCTS:
            if (product['category'] == 'Treatment' or product['category'] == 'Serum') and concern.lower() in product['for_concern'].lower():
                if product not in recommended_products['treatments']:
                    recommended_products['treatments'].append(product)
    
    # Always recommend sunscreen
    for product in ALL_PRODUCTS:
        if product['category'] == 'Sunscreen' and (skin_type.lower() in product['for_skin_type'].lower() or 'all' in product['for_skin_type'].lower()):
            recommended_products['sunscreens'].append(product)
    
    # Limit to top recommendations in each category
    for category in recommended_products:
        recommended_products[category] = recommended_products[category][:3]
    
    return recommended_products

def search_products(query):
    """
    Search for products by name, brand, category, or concern
    
    Args:
        query: Search string
        
    Returns:
        list: Matching products
    """
    query = query.lower()
    matching_products = []
    
    for product in ALL_PRODUCTS:
        if (query in product['name'].lower() or 
            query in product['brand'].lower() or 
            query in product['category'].lower() or 
            query in product['for_concern'].lower() or
            query in product['for_skin_type'].lower()):
            matching_products.append(product)
    
    return matching_products

# Sample product data
# In a real application, this would come from a database
ALL_PRODUCTS = [
    {
        'id': 1,
        'name': 'Gentle Foaming Cleanser',
        'brand': 'CeraVe',
        'category': 'Cleanser',
        'price': 14.99,
        'description': 'A gentle foaming cleanser that removes excess oil, dirt, and makeup while maintaining the skin\'s barrier.',
        'for_skin_type': 'Normal, Oily, Combination',
        'for_concern': 'Acne, Oiliness',
        'ingredients': 'Water, Cocamidopropyl Hydroxysultaine, Glycerin, Sodium Chloride, Sodium Lauroyl Sarcosinate, PEG-150 Pentaerythrityl Tetrastearate, Niacinamide, Ceramide NP, Ceramide AP, Ceramide EOP',
        'image': '/static/images/products/cerave_foaming_cleanser.jpg'
    },
    {
        'id': 2,
        'name': 'Hydrating Facial Cleanser',
        'brand': 'CeraVe',
        'category': 'Cleanser',
        'price': 15.99,
        'description': 'A hydrating cleanser that removes dirt and makeup while hydrating the skin.',
        'for_skin_type': 'Normal, Dry',
        'for_concern': 'Dryness, Sensitivity',
        'ingredients': 'Water, Glycerin, Cetearyl Alcohol, PEG-40 Stearate, Stearyl Alcohol, Potassium Phosphate, Ceramide NP, Ceramide AP, Ceramide EOP',
        'image': '/static/images/products/cerave_hydrating_cleanser.jpg'
    },
    {
        'id': 3,
        'name': 'Daily Moisturizing Lotion',
        'brand': 'CeraVe',
        'category': 'Moisturizer',
        'price': 13.99,
        'description': 'A lightweight, oil-free moisturizer that hydrates the skin.',
        'for_skin_type': 'Normal, Dry',
        'for_concern': 'Dryness',
        'ingredients': 'Water, Glycerin, Caprylic/Capric Triglyceride, Cetearyl Alcohol, Cetyl Alcohol, Potassium Phosphate, Ceramide NP, Ceramide AP, Ceramide EOP',
        'image': '/static/images/products/cerave_daily_lotion.jpg'
    },
    {
        'id': 4,
        'name': 'PM Facial Moisturizing Lotion',
        'brand': 'CeraVe',
        'category': 'Moisturizer',
        'price': 16.99,
        'description': 'A night cream that provides overnight hydration and helps restore the skin\'s barrier.',
        'for_skin_type': 'All',
        'for_concern': 'Dryness, Aging',
        'ingredients': 'Water, Glycerin, Caprylic/Capric Triglyceride, Niacinamide, Cetearyl Alcohol, Potassium Phosphate, Ceramide NP, Ceramide AP, Ceramide EOP',
        'image': '/static/images/products/cerave_pm_lotion.jpg'
    },
    {
        'id': 5,
        'name': 'Retinol Serum',
        'brand': 'The Ordinary',
        'category': 'Serum',
        'price': 9.99,
        'description': 'A retinol treatment that helps reduce the appearance of fine lines and wrinkles.',
        'for_skin_type': 'All',
        'for_concern': 'Aging, Wrinkles',
        'ingredients': 'Aqua, Glycerin, Propanediol, Retinol, Polysorbate 20, Sodium Hyaluronate, Tocopherol, Squalane',
        'image': '/static/images/products/ordinary_retinol.jpg'
    },
    {
        'id': 6,
        'name': 'Niacinamide 10% + Zinc 1%',
        'brand': 'The Ordinary',
        'category': 'Serum',
        'price': 5.99,
        'description': 'A niacinamide treatment that helps reduce the appearance of skin blemishes and congestion.',
        'for_skin_type': 'Oily, Combination',
        'for_concern': 'Acne, Oiliness, Pigmentation',
        'ingredients': 'Aqua, Niacinamide, Pentylene Glycol, Zinc PCA, Tamarindus Indica Seed Gum, Xanthan Gum, Isoceteth-20',
        'image': '/static/images/products/ordinary_niacinamide.jpg'
    },
    {
        'id': 7,
        'name': 'AHA 30% + BHA 2% Peeling Solution',
        'brand': 'The Ordinary',
        'category': 'Treatment',
        'price': 7.99,
        'description': 'An exfoliating solution that helps improve skin texture and brightness.',
        'for_skin_type': 'Normal, Oily, Combination',
        'for_concern': 'Acne, Pigmentation, Texture',
        'ingredients': 'Glycolic Acid, Salicylic Acid, Panthenol, Sodium Hyaluronate, Tasmanian Pepperberry, Grape Seed Extract',
        'image': '/static/images/products/ordinary_aha_bha.jpg'
    },
    {
        'id': 8,
        'name': 'Vitamin C Suspension 23% + HA Spheres 2%',
        'brand': 'The Ordinary',
        'category': 'Treatment',
        'price': 5.99,
        'description': 'A vitamin C treatment that helps improve skin brightness and reduce signs of aging.',
        'for_skin_type': 'All',
        'for_concern': 'Pigmentation, Aging, Dullness',
        'ingredients': 'Ascorbic Acid, Squalane, Isodecyl Neopentanoate, Simmondsia Chinensis Seed Oil, Sodium Hyaluronate'
    },
    {
        'id': 9,
        'name': 'Ultra Facial Cream',
        'brand': 'Kiehl\'s',
        'category': 'Moisturizer',
        'price': 32.99,
        'description': 'A moisturizer that provides 24-hour hydration for all skin types.',
        'for_skin_type': 'All',
        'for_concern': 'Dryness',
        'ingredients': 'Water, Glycerin, Squalane, Glyceryl Stearate, PEG-100 Stearate, Butyrospermum Parkii Butter'
    },
    {
        'id': 10,
        'name': 'Dramatically Different Moisturizing Lotion+',
        'brand': 'Clinique',
        'category': 'Moisturizer',
        'price': 29.99,
        'description': 'A dermatologist-developed face moisturizer that helps strengthen the skin\'s barrier.',
        'for_skin_type': 'Dry, Combination',
        'for_concern': 'Dryness',
        'ingredients': 'Water, Mineral Oil, Glycerin, Petrolatum, Stearic Acid, Glyceryl Stearate, Sesamum Indicum Seed Oil'
    },
    {
        'id': 11,
        'name': 'Hyaluronic Acid 2% + B5',
        'brand': 'The Ordinary',
        'category': 'Serum',
        'price': 6.99,
        'description': 'A hydrating formula with ultra-pure, vegan hyaluronic acid.',
        'for_skin_type': 'All',
        'for_concern': 'Dryness, Dehydration',
        'ingredients': 'Aqua, Sodium Hyaluronate, Pentylene Glycol, Propanediol, Sodium Hyaluronate Crosspolymer, Panthenol'
    },
    {
        'id': 12,
        'name': 'UV Clear Broad-Spectrum SPF 46',
        'brand': 'EltaMD',
        'category': 'Sunscreen',
        'price': 37.99,
        'description': 'A lightweight, oil-free sunscreen that helps calm and protect sensitive skin.',
        'for_skin_type': 'All, Sensitive',
        'for_concern': 'UV Protection, Acne, Sensitivity',
        'ingredients': 'Zinc Oxide 9.0%, Octinoxate 7.5%, Niacinamide, Hyaluronic Acid, Lactic Acid, Vitamin E'
    },
    {
        'id': 13,
        'name': 'Unseen Sunscreen SPF 40',
        'brand': 'Supergoop!',
        'category': 'Sunscreen',
        'price': 35.99,
        'description': 'An invisible, weightless, scentless sunscreen with SPF 40 that leaves a velvety finish.',
        'for_skin_type': 'All',
        'for_concern': 'UV Protection',
        'ingredients': 'Avobenzone 3%, Homosalate 8%, Octisalate 5%, Octocrylene 4%, Meadowfoam Seed Oil, Red Algae'
    },
    {
        'id': 14,
        'name': 'Purifying Foam Cleanser',
        'brand': 'La Roche-Posay',
        'category': 'Cleanser',
        'price': 19.99,
        'description': 'A foaming cleanser that removes excess oil and impurities while respecting the skin\'s pH.',
        'for_skin_type': 'Oily, Combination',
        'for_concern': 'Acne, Oiliness',
        'ingredients': 'Water, Sodium Laureth Sulfate, PEG-8, Glycerin, Coco-Betaine, PEG-120 Methyl Glucose Dioleate'
    },
    {
        'id': 15,
        'name': 'Hydro Boost Water Gel',
        'brand': 'Neutrogena',
        'category': 'Moisturizer',
        'price': 21.99,
        'description': 'A lightweight gel moisturizer that instantly quenches dry skin.',
        'for_skin_type': 'Normal, Oily, Combination',
        'for_concern': 'Dryness, Dehydration',
        'ingredients': 'Water, Dimethicone, Glycerin, Sodium Hyaluronate, Dimethicone/Vinyl Dimethicone Crosspolymer'
    },
    {
        'id': 16,
        'name': 'Effaclar Duo+',
        'brand': 'La Roche-Posay',
        'category': 'Treatment',
        'price': 32.99,
        'description': 'A dual action acne treatment that targets blemishes and helps prevent marks.',
        'for_skin_type': 'Oily, Combination',
        'for_concern': 'Acne, Pigmentation',
        'ingredients': 'Water, Glycerin, Dimethicone, Niacinamide, Salicylic Acid, Capryloyl Salicylic Acid'
    },
    {
        'id': 17,
        'name': 'Toleriane Double Repair Face Moisturizer',
        'brand': 'La Roche-Posay',
        'category': 'Moisturizer',
        'price': 19.99,
        'description': 'A daily moisturizer with ceramides and niacinamide to restore skin\'s barrier.',
        'for_skin_type': 'Dry, Sensitive',
        'for_concern': 'Dryness, Sensitivity',
        'ingredients': 'Water, Glycerin, Dimethicone, Niacinamide, Ceramide NP, Ceramide AP, Ceramide EOP'
    },
    {
        'id': 18,
        'name': 'Skin Balancing Pore-Reducing Toner',
        'brand': 'Paula\'s Choice',
        'category': 'Toner',
        'price': 24.99,
        'description': 'A toner that minimizes the appearance of pores and reduces excess oil.',
        'for_skin_type': 'Combination, Oily',
        'for_concern': 'Oiliness, Large Pores',
        'ingredients': 'Water, Butylene Glycol, Niacinamide, Adenosine Phosphate, Phospholipids, Tocopherol'
    },
    {
        'id': 19,
        'name': 'Calm Redness Relief SPF 30 Mineral Moisturizer',
        'brand': 'Paula\'s Choice',
        'category': 'Sunscreen',
        'price': 29.99,
        'description': 'A mineral-based sunscreen that calms redness and provides SPF 30 protection.',
        'for_skin_type': 'Sensitive, Dry',
        'for_concern': 'UV Protection, Redness, Sensitivity',
        'ingredients': 'Zinc Oxide 6%, Titanium Dioxide 5%, Water, Cyclopentasiloxane, Dimethicone, Glycerin'
    },
    {
        'id': 20,
        'name': 'C E Ferulic',
        'brand': 'SkinCeuticals',
        'category': 'Serum',
        'price': 169.99,
        'description': 'A vitamin C serum that delivers advanced environmental protection and improves the appearance of lines and wrinkles.',
        'for_skin_type': 'All',
        'for_concern': 'Aging, Pigmentation, Dullness',
        'ingredients': 'L-Ascorbic Acid, Ethoxydiglycol, Alpha Tocopherol, Ferulic Acid, Glycerin, Propylene Glycol'
    }
]
