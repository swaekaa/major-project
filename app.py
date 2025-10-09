import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
import base64
import cv2
import numpy as np
from skin_analysis import analyze_skin
from products_data import get_product_recommendations, search_products, get_all_products

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Initialize database base class
class Base(DeclarativeBase):
    pass

# Initialize app and database
db = SQLAlchemy(model_class=Base)
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key_for_development")

# Configure database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///cosmetics.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Configure max content length for file uploads (64MB)
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024 * 1024

# Initialize the app with the extension
db.init_app(app)

with app.app_context():
    # Import models to create tables
    import models  # noqa: F401
    db.create_all()

@app.route('/')
def index():
    """Home page route"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze uploaded image and provide skin assessment"""
    try:
        if 'image' not in request.files and 'imageData' not in request.form:
            flash('No image uploaded', 'danger')
            return redirect(url_for('index'))
        
        app.logger.debug("Starting image processing")
        
        # Process image from file upload or canvas data
        image = None
        if 'image' in request.files and request.files['image'].filename:
            try:
                image_file = request.files['image']
                # Get content type for validation
                content_type = image_file.content_type
                if not content_type or not content_type.startswith('image/'):
                    flash('Invalid file type. Please upload an image file.', 'danger')
                    return redirect(url_for('index'))
                    
                # Log file information
                app.logger.debug(f"Processing uploaded file: {image_file.filename}, type: {content_type}")
                
                # Read image as bytes
                image_bytes = image_file.read()
                if not image_bytes:
                    flash('Empty image file uploaded', 'danger')
                    return redirect(url_for('index'))
                    
                # Convert to numpy array for OpenCV
                nparr = np.frombuffer(image_bytes, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if image is None:
                    flash('Could not decode the image. Please try a different file.', 'danger')
                    return redirect(url_for('index'))
            except Exception as e:
                app.logger.error(f"Error processing uploaded file: {str(e)}")
                flash('Error processing uploaded file. Please try a different image.', 'danger')
                return redirect(url_for('index'))
        elif 'imageData' in request.form:
            try:
                # Process from canvas data
                image_data = request.form['imageData']
                
                # Validate data URL format
                if not image_data or not image_data.startswith('data:image/'):
                    flash('Invalid image data', 'danger')
                    return redirect(url_for('index'))
                
                # Extract base64 part
                image_data = image_data.split(',')[1]
                app.logger.debug(f"Processing canvas data (length: {len(image_data)})")
                
                image_bytes = base64.b64decode(image_data)
                nparr = np.frombuffer(image_bytes, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if image is None:
                    flash('Could not decode the canvas image. Please try again.', 'danger')
                    return redirect(url_for('index'))
            except Exception as e:
                app.logger.error(f"Error processing canvas data: {str(e)}")
                flash('Error processing canvas data. Please try again or upload an image file.', 'danger')
                return redirect(url_for('index'))
        
        if image is None:
            flash('No valid image was provided', 'danger')
            return redirect(url_for('index'))
            
        app.logger.debug(f"Image loaded, shape: {image.shape if hasattr(image, 'shape') else 'unknown'}")
        
        # Analyze skin condition
        analysis_results = analyze_skin(image)
        app.logger.debug("Skin analysis completed")
        
        # Store results in session for use on results page
        session['analysis_results'] = analysis_results
        
        # Get product recommendations based on analysis
        recommendations = get_product_recommendations(analysis_results)
        app.logger.debug(f"Got {len(recommendations.get('primary', []))} primary recommendations")
        session['recommendations'] = recommendations
        
        # Redirect to analysis results page
        return redirect(url_for('analysis_results'))
        
    except Exception as e:
        app.logger.error(f"Error processing image: {str(e)}")
        flash('We encountered an issue processing your image. Please try uploading a different photo with good lighting and a clear view of your face.', 'danger')
        return redirect(url_for('index'))

@app.route('/results')
def analysis_results():
    """Display analysis results and product recommendations"""
    # Get data from session
    analysis_results = session.get('analysis_results')
    recommendations = session.get('recommendations')
    
    if not analysis_results:
        flash('No analysis data found. Please upload an image first.', 'warning')
        return redirect(url_for('index'))
    
    return render_template('analysis.html', 
                          analysis=analysis_results,
                          recommendations=recommendations)

@app.route('/products')
def products():
    """Display all available products"""
    all_products = get_all_products()
    
    # Fetch and update product images
    try:
        from image_service import fetch_product_images
        fetch_product_images(all_products)
    except Exception as e:
        app.logger.error(f"Error fetching product images: {e}")
    
    return render_template('products.html', products=all_products)

@app.route('/search')
def search():
    """Search for products"""
    query = request.args.get('query', '')
    if not query:
        return render_template('search.html', products=[], query='')
    
    results = search_products(query)
    return render_template('search.html', products=results, query=query)

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    app.logger.error(f"Server error: {str(e)}")
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
