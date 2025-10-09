import cv2
import numpy as np
import logging
from ml_model import predict_skin_features

def analyze_skin(image):
    """
    Analyze skin condition from an image
    
    Args:
        image: OpenCV image (numpy array)
        
    Returns:
        dict: Analysis results with skin features
    """
    # Preprocess image
    processed_image = preprocess_image(image)
    
    # Extract skin features
    skin_features = extract_skin_features(processed_image)
    
    # Run through ML model
    prediction = predict_skin_features(skin_features)
    
    # Create result dictionary
    analysis_results = {
        'skin_type': prediction['skin_type'],
        'moisture': {
            'level': prediction['moisture_level'],
            'score': round(prediction['moisture_score'] * 100),
            'status': get_status_label(prediction['moisture_score'])
        },
        'oiliness': {
            'level': prediction['oil_level'],
            'score': round(prediction['oil_score'] * 100),
            'status': get_status_label(prediction['oil_score'])
        },
        'sensitivity': {
            'level': prediction['sensitivity_level'],
            'score': round(prediction['sensitivity_score'] * 100),
            'status': get_status_label(prediction['sensitivity_score'])
        },
        'pigmentation': {
            'level': prediction['pigmentation_level'],
            'score': round(prediction['pigmentation_score'] * 100),
            'status': get_status_label(prediction['pigmentation_score'])
        },
        'wrinkles': {
            'level': prediction['wrinkles_level'],
            'score': round(prediction['wrinkles_score'] * 100),
            'status': get_status_label(prediction['wrinkles_score'])
        },
        'acne': {
            'level': prediction['acne_level'],
            'score': round(prediction['acne_score'] * 100),
            'status': get_status_label(prediction['acne_score'])
        },
        'primary_concerns': prediction['primary_concerns'],
        'overall_health': round(prediction['overall_health'] * 100)
    }
    
    return analysis_results

def preprocess_image(image):
    """
    Preprocess image for analysis
    
    Args:
        image: OpenCV image (numpy array)
        
    Returns:
        processed_image: Preprocessed image
    """
    try:
        # Check if image is valid
        if image is None or image.size == 0:
            # Return a default blank image if input is invalid
            return np.zeros((300, 300, 3), dtype=np.uint8)
            
        # Calculate the maximum dimension for initial resize to limit memory usage
        height, width = image.shape[:2]
        max_dimension = 800
        
        # Only resize if the image is larger than max_dimension
        if height > max_dimension or width > max_dimension:
            if height > width:
                new_height = max_dimension
                new_width = int(width * (max_dimension / height))
            else:
                new_width = max_dimension
                new_height = int(height * (max_dimension / width))
            
            # Use INTER_AREA for downscaling to avoid artifacts
            resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
        else:
            resized = image
        
        # Convert to RGB if it's BGR
        if len(resized.shape) == 3 and resized.shape[2] == 3:
            rgb_image = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        else:
            # Handle grayscale images
            if len(resized.shape) == 2:
                rgb_image = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)
            else:
                rgb_image = resized
        
        # Apply face detection and extract face region
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
        
        # Detect faces with different scale factors for more reliability
        faces = face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(30, 30))
        
        # If face detected, crop to face
        if len(faces) > 0:
            # Use the largest face by area
            max_area = 0
            max_face = None
            for face in faces:
                x, y, w, h = face
                area = w * h
                if area > max_area:
                    max_area = area
                    max_face = face
            
            # Check if we found a valid face
            if max_face is not None:        
                x, y, w, h = max_face
                # Make sure the coordinates are within the image bounds
                x = max(0, x)
                y = max(0, y)
                w = min(w, rgb_image.shape[1] - x)
                h = min(h, rgb_image.shape[0] - y)
                
                # Only proceed if we have a valid region
                if w > 0 and h > 0:
                    face_img = rgb_image[y:y+h, x:x+w]
                    
                    # Resize face to standard size
                    face_img = cv2.resize(face_img, (200, 200), interpolation=cv2.INTER_AREA)
                    return face_img
        
        # If no face detected, use the whole image resized to a standard size
        return cv2.resize(rgb_image, (300, 300), interpolation=cv2.INTER_AREA)
        
    except Exception as e:
        logging.error(f"Error in preprocess_image: {str(e)}")
        # Return a default image in case of any errors
        return np.zeros((300, 300, 3), dtype=np.uint8)

def extract_skin_features(image):
    """
    Extract skin features from processed image
    
    Args:
        image: Preprocessed OpenCV image
        
    Returns:
        dict: Extracted skin features
    """
    try:
        # Make sure the image is valid and has the right dimensions
        if image is None or image.size == 0:
            logging.error("Invalid image in extract_skin_features")
            # Return default features
            return {
                'rgb_means': np.array([128, 128, 128]),
                'hsv_means': np.array([0, 0, 128]),
                'lab_means': np.array([50, 0, 0]),
                'texture_mean': 0.5,
                'texture_std': 0.1,
                'edge_density': 0.1
            }
        
        # Ensure the image has 3 channels
        if len(image.shape) != 3 or image.shape[2] != 3:
            logging.warning("Image doesn't have 3 channels, converting.")
            if len(image.shape) == 2:  # Handle grayscale
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            else:
                # Create a new 3-channel image
                image = cv2.resize(image, (200, 200))
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                
        # Convert to various color spaces
        hsv_img = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        lab_img = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        gray_img = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Extract color features
        rgb_means = image.mean(axis=(0, 1))
        hsv_means = hsv_img.mean(axis=(0, 1))
        lab_means = lab_img.mean(axis=(0, 1))
        
        # Texture analysis
        # Apply Gabor filter to detect wrinkles and texture patterns
        gabor_kernel = cv2.getGaborKernel((21, 21), 8.0, np.pi/4, 10.0, 0.5, 0, ktype=cv2.CV_32F)
        filtered_img = cv2.filter2D(gray_img, cv2.CV_8UC3, gabor_kernel)
        texture_mean = filtered_img.mean()
        texture_std = filtered_img.std()
        
        # Edge detection for wrinkles and spots
        edges = cv2.Canny(gray_img, 50, 150)
        edge_density = np.sum(edges) / (edges.shape[0] * edges.shape[1])
        
        # Create feature dictionary
        features = {
            'rgb_means': rgb_means,
            'hsv_means': hsv_means,
            'lab_means': lab_means,
            'texture_mean': texture_mean,
            'texture_std': texture_std,
            'edge_density': edge_density
        }
        
        return features
        
    except Exception as e:
        logging.error(f"Error in extract_skin_features: {str(e)}")
        # Return default features in case of errors
        return {
            'rgb_means': np.array([128, 128, 128]),
            'hsv_means': np.array([0, 0, 128]),
            'lab_means': np.array([50, 0, 0]),
            'texture_mean': 0.5,
            'texture_std': 0.1,
            'edge_density': 0.1
        }

def get_status_label(score):
    """Convert numerical score to status label"""
    if score >= 0.8:
        return "Excellent"
    elif score >= 0.6:
        return "Good"
    elif score >= 0.4:
        return "Average"
    elif score >= 0.2:
        return "Fair"
    else:
        return "Poor"
