from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import json
import os
from datetime import datetime

app = Flask(__name__)

# =====================================================
# MongoDB Atlas Connection
# Replace with your actual MongoDB Atlas connection string
# =====================================================
MONGO_URI = "mongodb+srv://flaskuser:madnick666@cluster0.z6ol7zf.mongodb.net/?retryWrites=true&w=majority"

# Initialize MongoDB client
try:
    client = MongoClient(MONGO_URI)
    db = client['flask_database']       # Database name
    collection = db['form_data']        # Collection name
    # Test connection
    client.admin.command('ping')
    print("✅ MongoDB connected successfully!")
except PyMongoError as e:
    print(f"❌ MongoDB connection error: {e}")
    client = None

# =====================================================
# PART 1: API ROUTE - Returns JSON from file
# =====================================================

@app.route('/')
def index():
    """Home page with navigation links"""
    return render_template('index.html')


@app.route('/api', methods=['GET'])
def api():
    """
    API Route - Reads data from data.json and returns as JSON
    """
    try:
        # Get the path to data.json
        file_path = os.path.join(os.path.dirname(__file__), 'data.json')
        
        # Read data from the JSON file
        with open(file_path, 'r') as file:
            data = json.load(file)
        
        # Return JSON response
        return jsonify({
            "status": "success",
            "message": "Data retrieved successfully from backend file",
            "data": data
        }), 200
        
    except FileNotFoundError:
        return jsonify({
            "status": "error",
            "message": "Data file not found"
        }), 404
        
    except json.JSONDecodeError:
        return jsonify({
            "status": "error",
            "message": "Invalid JSON format in data file"
        }), 500
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# =====================================================
# PART 2: MONGODB FORM SUBMISSION
# =====================================================

@app.route('/form', methods=['GET'])
def form():
    """Display the form page"""
    return render_template('form.html', error=None)


@app.route('/submit', methods=['POST'])
def submit():
    """
    Handle form submission:
    - Success: Redirect to success page
    - Error: Show error on same page (no redirect)
    """
    try:
        # Check if MongoDB is connected
        if client is None:
            return render_template('form.html', 
                error="Database connection not available. Please try again later.")
        
        # Get form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        
        # Validate: Check if all fields are filled
        if not name or not email or not message:
            return render_template('form.html', 
                error="All fields are required. Please fill in all fields.")
        
        # Validate: Check email format
        if '@' not in email or '.' not in email:
            return render_template('form.html', 
                error="Please enter a valid email address.")
        
        # Create document to insert
        document = {
            "name": name,
            "email": email,
            "message": message,
            "submitted_at": datetime.utcnow()
        }
        
        # Insert into MongoDB Atlas
        result = collection.insert_one(document)
        
        # Check if insertion was successful
        if result.inserted_id:
            # SUCCESS: Redirect to success page
            return redirect(url_for('success'))
        else:
            # ERROR: Stay on same page with error
            return render_template('form.html', 
                error="Failed to insert data. Please try again.")
            
    except PyMongoError as e:
        # MongoDB specific error - stay on same page
        return render_template('form.html', 
            error=f"Database error: {str(e)}")
        
    except Exception as e:
        # General error - stay on same page
        return render_template('form.html', 
            error=f"An error occurred: {str(e)}")


@app.route('/success')
def success():
    """Success page - shown after successful form submission"""
    return render_template('success.html')


# =====================================================
# BONUS: View all entries from MongoDB
# =====================================================

@app.route('/api/entries', methods=['GET'])
def get_entries():
    """Get all form entries from MongoDB"""
    try:
        if client is None:
            return jsonify({"error": "Database not connected"}), 500
        
        # Fetch all documents (exclude _id for cleaner output)
        entries = []
        for doc in collection.find():
            entries.append({
                "name": doc.get("name"),
                "email": doc.get("email"),
                "message": doc.get("message"),
                "submitted_at": str(doc.get("submitted_at"))
            })
        
        return jsonify({
            "status": "success",
            "total_entries": len(entries),
            "data": entries
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =====================================================
# Run the application
# =====================================================

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Flask Server Starting...")
    print("="*50)
    print("📍 Home Page:    http://127.0.0.1:5000/")
    print("📍 API Route:    http://127.0.0.1:5000/api")
    print("📍 Form Page:    http://127.0.0.1:5000/form")
    print("📍 All Entries:  http://127.0.0.1:5000/api/entries")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)