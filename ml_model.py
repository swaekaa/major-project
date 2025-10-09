import numpy as np
from sklearn.preprocessing import StandardScaler

def predict_skin_features(features):
    """
    Use a machine learning model to predict skin features from extracted image features
    
    Args:
        features: Dictionary of image features
        
    Returns:
        dict: Predicted skin characteristics
    """
    # This is a simplified model that would normally be a trained ML model
    # In a production system, you would load a pre-trained model from disk
    
    # Extract features into a standardized form
    feature_vector = np.array([
        features['rgb_means'][0], 
        features['rgb_means'][1], 
        features['rgb_means'][2],
        features['hsv_means'][0], 
        features['hsv_means'][1], 
        features['hsv_means'][2],
        features['lab_means'][0], 
        features['lab_means'][1], 
        features['lab_means'][2],
        features['texture_mean'],
        features['texture_std'],
        features['edge_density']
    ]).reshape(1, -1)
    
    # Normalize features (this would use a fitted scaler in production)
    # Here we're just simulating normalization
    normalized_features = feature_vector / np.array([255, 255, 255, 180, 255, 255, 100, 255, 255, 255, 100, 1])
    
    # Calculate characteristics based on features
    # In a real ML system, these would be model outputs
    
    # Skin type determination
    h_mean = features['hsv_means'][0]
    s_mean = features['hsv_means'][1]
    v_mean = features['hsv_means'][2]
    
    # Determine skin moisture based on L channel in LAB and saturation in HSV
    moisture_score = calculate_moisture_score(features)
    
    # Determine oiliness from color features
    oil_score = calculate_oil_score(features)
    
    # Sensitivity from texture and color variation
    sensitivity_score = calculate_sensitivity_score(features)
    
    # Pigmentation from color uniformity
    pigmentation_score = calculate_pigmentation_score(features)
    
    # Wrinkles from edge detection
    wrinkles_score = calculate_wrinkles_score(features)
    
    # Acne from texture features
    acne_score = calculate_acne_score(features)
    
    # Determine primary skin type
    if oil_score > 0.7:
        skin_type = "Oily"
    elif oil_score < 0.3:
        if moisture_score < 0.4:
            skin_type = "Dry"
        else:
            skin_type = "Normal"
    else:
        skin_type = "Combination"
    
    # Determine moisture level label
    if moisture_score > 0.7:
        moisture_level = "Well Hydrated"
    elif moisture_score > 0.4:
        moisture_level = "Adequately Hydrated"
    else:
        moisture_level = "Dehydrated"
    
    # Determine oil level label
    if oil_score > 0.7:
        oil_level = "Excess Oil"
    elif oil_score > 0.4:
        oil_level = "Balanced"
    else:
        oil_level = "Low Oil"
    
    # Determine sensitivity level
    if sensitivity_score > 0.7:
        sensitivity_level = "Very Sensitive"
    elif sensitivity_score > 0.4:
        sensitivity_level = "Somewhat Sensitive"
    else:
        sensitivity_level = "Not Sensitive"
    
    # Determine pigmentation level
    if pigmentation_score > 0.7:
        pigmentation_level = "Significant Pigmentation"
    elif pigmentation_score > 0.4:
        pigmentation_level = "Moderate Pigmentation"
    else:
        pigmentation_level = "Even Tone"
    
    # Determine wrinkles level
    if wrinkles_score > 0.7:
        wrinkles_level = "Fine Lines & Wrinkles"
    elif wrinkles_score > 0.4:
        wrinkles_level = "Early Signs of Aging"
    else:
        wrinkles_level = "Minimal Lines"
    
    # Determine acne level
    if acne_score > 0.7:
        acne_level = "Acne-Prone"
    elif acne_score > 0.4:
        acne_level = "Occasional Breakouts"
    else:
        acne_level = "Clear"
    
    # Determine primary concerns (top 2 issues)
    concerns = []
    scores = [
        ("Dryness", 1 - moisture_score),
        ("Oiliness", oil_score),
        ("Sensitivity", sensitivity_score),
        ("Pigmentation", pigmentation_score),
        ("Aging", wrinkles_score),
        ("Acne", acne_score)
    ]
    
    # Sort by score in descending order and get top 2
    scores.sort(key=lambda x: x[1], reverse=True)
    if scores[0][1] > 0.4:  # Only add if it's an actual concern
        concerns.append(scores[0][0])
    if scores[1][1] > 0.3:  # Only add if it's an actual concern
        concerns.append(scores[1][0])
    
    # Calculate overall skin health (inverse of average issues)
    overall_health = 1 - ((1 - moisture_score) + oil_score + sensitivity_score + 
                           pigmentation_score + wrinkles_score + acne_score) / 6
    
    # Create result dictionary
    result = {
        'skin_type': skin_type,
        'moisture_level': moisture_level,
        'moisture_score': moisture_score,
        'oil_level': oil_level,
        'oil_score': oil_score,
        'sensitivity_level': sensitivity_level,
        'sensitivity_score': sensitivity_score,
        'pigmentation_level': pigmentation_level,
        'pigmentation_score': pigmentation_score,
        'wrinkles_level': wrinkles_level,
        'wrinkles_score': wrinkles_score,
        'acne_level': acne_level,
        'acne_score': acne_score,
        'primary_concerns': concerns,
        'overall_health': overall_health
    }
    
    return result

def calculate_moisture_score(features):
    """Calculate skin moisture score"""
    # Higher L in LAB and lower S in HSV often indicates more moisture
    l_value = features['lab_means'][0] / 100  # Normalize to 0-1
    s_value = 1 - (features['hsv_means'][1] / 255)  # Invert so higher = more moisture
    
    # Use a weighted combination (65% L-value, 35% S-value)
    moisture_score = (0.65 * l_value + 0.35 * s_value)
    
    # Keep in 0-1 range
    return max(0, min(1, moisture_score))

def calculate_oil_score(features):
    """Calculate skin oiliness score"""
    # Higher S and V in HSV often indicates more oil
    s_value = features['hsv_means'][1] / 255
    v_value = features['hsv_means'][2] / 255
    
    # Use weighted combination
    oil_score = 0.7 * s_value + 0.3 * v_value
    
    # Adjust based on texture features (oily skin often has specific texture)
    texture_factor = features['texture_std'] / 100
    oil_score = 0.8 * oil_score + 0.2 * texture_factor
    
    # Keep in 0-1 range
    return max(0, min(1, oil_score))

def calculate_sensitivity_score(features):
    """Calculate skin sensitivity score"""
    # Sensitive skin often has more red tones (higher R in RGB)
    r_value = features['rgb_means'][0] / 255
    g_value = features['rgb_means'][1] / 255
    b_value = features['rgb_means'][2] / 255
    
    # Red prominence calculation
    red_prominence = r_value - ((g_value + b_value) / 2)
    red_prominence = (red_prominence + 1) / 2  # Normalize to 0-1
    
    # Sensitive skin often has more texture variation
    texture_variation = features['texture_std'] / 100
    
    # Combined score (higher = more sensitive)
    sensitivity_score = 0.6 * red_prominence + 0.4 * texture_variation
    
    # Keep in 0-1 range
    return max(0, min(1, sensitivity_score))

def calculate_pigmentation_score(features):
    """Calculate skin pigmentation/unevenness score"""
    # Pigmentation relates to color variation and specific color patterns
    a_value = abs(features['lab_means'][1] - 128) / 128  # Distance from neutral in a channel
    b_value = abs(features['lab_means'][2] - 128) / 128  # Distance from neutral in b channel
    
    # Edge density relates to tone transitions
    edge_density = features['edge_density']
    
    # Combined score
    pigmentation_score = 0.4 * a_value + 0.3 * b_value + 0.3 * edge_density
    
    # Keep in 0-1 range
    return max(0, min(1, pigmentation_score))

def calculate_wrinkles_score(features):
    """Calculate wrinkles and fine lines score"""
    # Wrinkles are primarily detected through edge detection
    edge_density = features['edge_density']
    
    # Texture standard deviation can indicate wrinkles
    texture_std = features['texture_std'] / 100
    
    # Combined score
    wrinkles_score = 0.7 * edge_density + 0.3 * texture_std
    
    # Keep in 0-1 range
    return max(0, min(1, wrinkles_score))

def calculate_acne_score(features):
    """Calculate acne and blemish score"""
    # Acne relates to texture, color patterns, and edge features
    texture_std = features['texture_std'] / 100
    edge_density = features['edge_density']
    
    # Color features that might indicate inflammation
    r_value = features['rgb_means'][0] / 255
    a_value = (features['lab_means'][1] - 128) / 128  # a channel in LAB (redness)
    
    # Combined score (weighted combination)
    acne_score = 0.3 * texture_std + 0.3 * edge_density + 0.2 * r_value + 0.2 * a_value
    
    # Keep in 0-1 range
    return max(0, min(1, acne_score))
