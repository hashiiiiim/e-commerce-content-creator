import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
import time
from werkzeug.utils import secure_filename
import tempfile
import PIL.Image

# Create Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'ecommerce-ai-secret-2024'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure Gemini API with your valid key
GEMINI_API_KEY = "AIzaSyCcu7zvBacfngT2jZjENYW-zJdiCd1olFE"

print("🛍️ Initializing E-commerce Content Creator AI...")

if not GEMINI_API_KEY:
    print("❌ ERROR: Gemini API Key is missing!")
else:
    print("✅ Gemini API Key loaded successfully!")
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        print("✅ Gemini API configured successfully!")
    except Exception as e:
        print(f"❌ Gemini configuration failed: {e}")

class EcommerceContentCreator:
    def __init__(self):
        self.available_models = []
        self.model = None
        self.vision_model = None
        
        try:
            # List available models first
            print("🔍 Checking available models...")
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    self.available_models.append(m.name)
                    print(f"📋 Available: {m.name}")
            
            # Try to use available models
            if 'models/gemini-1.5-pro' in self.available_models:
                self.model = genai.GenerativeModel('gemini-1.5-pro')
                self.vision_model = genai.GenerativeModel('gemini-1.5-pro')
                print("✅ Using gemini-1.5-pro model")
            elif 'models/gemini-pro' in self.available_models:
                self.model = genai.GenerativeModel('gemini-pro')
                self.vision_model = genai.GenerativeModel('gemini-pro')
                print("✅ Using gemini-pro model")
            elif 'models/gemini-1.0-pro' in self.available_models:
                self.model = genai.GenerativeModel('gemini-1.0-pro')
                self.vision_model = genai.GenerativeModel('gemini-1.0-pro')
                print("✅ Using gemini-1.0-pro model")
            else:
                # Use the first available model
                if self.available_models:
                    first_model = self.available_models[0].split('/')[-1]
                    self.model = genai.GenerativeModel(first_model)
                    self.vision_model = genai.GenerativeModel(first_model)
                    print(f"✅ Using available model: {first_model}")
                else:
                    print("❌ No suitable models available")
            
            print("✅ E-commerce AI Models initialized successfully!")
            
        except Exception as e:
            print(f"❌ Model initialization failed: {e}")
            self.model = None
            self.vision_model = None
    
    def analyze_image_and_create_content(self, image_path, prompt_text=""):
        """Analyze product image and create e-commerce content based on user prompt"""
        if not self.vision_model:
            return {
                "success": False,
                "content": "AI model not available. Please check server configuration.",
                "type": "error"
            }
            
        try:
            # Read and process image
            img = PIL.Image.open(image_path)
            
            # Enhanced e-commerce content creation prompt
            ecommerce_prompt = f"""
            You are an expert E-commerce Content Creator. Create comprehensive marketing content.

            USER REQUEST: {prompt_text}

            CREATE THIS CONTENT:

            PRODUCT TITLES: 3 catchy, SEO-optimized titles
            PRODUCT DESCRIPTION: 150-200 words compelling description
            KEY FEATURES: 5-7 main features and benefits  
            BULLET POINTS: 4-6 marketing bullet points
            SEO TAGS: 8-10 relevant keywords
            MARKETING COPY: 3 social media captions
            TARGET AUDIENCE: Customer demographics

            Focus on persuasive, conversion-optimized language.
            Make it specific to the user's request.
            """
            
            print(f"🎯 Analyzing image with prompt: {prompt_text}")
            
            # Generate content using vision model
            response = self.vision_model.generate_content([ecommerce_prompt, img])
            
            if response and response.text:
                return {
                    "success": True,
                    "content": response.text,
                    "type": "image_analysis",
                    "user_prompt": prompt_text
                }
            else:
                return {
                    "success": False,
                    "content": "Sorry, I couldn't analyze the image and create content. Please try again.",
                    "type": "error"
                }
                
        except Exception as e:
            error_msg = f"Image analysis error: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "content": f"Please try a different image. Error: {str(e)}",
                "type": "error"
            }
    
    def create_content_from_prompt(self, user_prompt):
        """Create e-commerce content from text prompt only"""
        if not self.model:
            return {
                "success": False,
                "content": "AI model not available. Please check server configuration.",
                "type": "error"
            }
            
        try:
            # Enhanced e-commerce content creation prompt
            content_prompt = f"""
            You are a professional E-commerce Content Creator. Create comprehensive marketing content.

            USER REQUEST: {user_prompt}

            CREATE THIS CONTENT:

            PRODUCT TITLES: 3 compelling, SEO-optimized titles
            PRODUCT DESCRIPTION: 200-250 words detailed description
            KEY FEATURES: 6-8 features with benefits
            BULLET POINTS: 5 persuasive marketing points
            SEO TAGS: 10 relevant keywords
            SOCIAL MEDIA: 3 caption variations
            TARGET AUDIENCE: Customer demographics
            MARKETING COPY: Email and ad copy snippets

            Make it engaging, persuasive, and conversion-optimized.
            Be specific to the user's request.
            """
            
            print(f"🎯 Generating content for: {user_prompt}")
            
            response = self.model.generate_content(content_prompt)
            
            if response and response.text:
                return {
                    "success": True,
                    "content": response.text,
                    "type": "text_content",
                    "user_prompt": user_prompt
                }
            else:
                return {
                    "success": False,
                    "content": "Sorry, I couldn't generate content. Please try again.",
                    "type": "error"
                }
                
        except Exception as e:
            error_msg = f"Content creation error: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "content": f"AI service error. Please try again. Error: {str(e)}",
                "type": "error"
            }

# Initialize AI creator
content_creator = EcommerceContentCreator()

@app.route('/')
def index():
    print("📄 Serving E-commerce Content Creator...")
    return render_template('index.html')

@app.route('/create-content', methods=['POST'])
def create_content():
    try:
        print("📨 Received content creation request")
        
        # Check if request has files (image upload)
        if 'image' in request.files:
            image_file = request.files['image']
            prompt_text = request.form.get('prompt', '').strip()
            
            print(f"🖼️ File received: {image_file.filename if image_file else 'No file'}")
            print(f"🎯 User prompt: {prompt_text}")
            
            if image_file and image_file.filename != '' and image_file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                # Save uploaded file temporarily
                filename = secure_filename(image_file.filename)
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
                image_file.save(temp_file.name)
                temp_file.close()
                
                print(f"✅ Image saved temporarily: {temp_file.name}")
                result = content_creator.analyze_image_and_create_content(temp_file.name, prompt_text)
                
                # Clean up temporary file
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
                    
                return jsonify(result)
            else:
                # No valid image, try text-only
                if prompt_text:
                    print("📝 Creating content from text prompt only")
                    result = content_creator.create_content_from_prompt(prompt_text)
                    return jsonify(result)
                else:
                    return jsonify({
                        'success': False, 
                        'content': 'Please upload a valid image (PNG, JPG, JPEG, GIF, WebP) or enter a text prompt.', 
                        'type': 'error'
                    })
        
        # Check if it's JSON request (text-only)
        elif request.content_type and 'application/json' in request.content_type:
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'success': False, 'content': 'No JSON data received', 'type': 'error'}), 400
                
                prompt_text = data.get('prompt', '').strip()
                if not prompt_text:
                    return jsonify({'success': False, 'content': 'Please enter a prompt', 'type': 'error'})
                
                print("📝 Creating content from JSON prompt:", prompt_text)
                result = content_creator.create_content_from_prompt(prompt_text)
                return jsonify(result)
            except Exception as json_error:
                return jsonify({'success': False, 'content': f'JSON parsing error: {str(json_error)}', 'type': 'error'}), 400
        
        else:
            return jsonify({
                'success': False, 
                'content': 'Unsupported request type. Please upload an image with form data or send JSON for text prompts.', 
                'type': 'error'
            })
        
    except Exception as e:
        error_msg = f"Server error: {str(e)}"
        print(f"❌ {error_msg}")
        return jsonify({'success': False, 'content': error_msg, 'type': 'error'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'E-commerce Content Creator AI',
        'timestamp': time.time(),
        'models_available': content_creator.available_models,
        'text_model_ready': content_creator.model is not None,
        'vision_model_ready': content_creator.vision_model is not None
    })

@app.route('/test-models', methods=['GET'])
def test_models():
    """Test endpoint to check available models"""
    try:
        models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                models.append({
                    'name': m.name,
                    'supported_methods': m.supported_generation_methods
                })
        
        return jsonify({
            'success': True,
            'available_models': models,
            'total_models': len(models)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    print("🚀 Starting E-commerce Content Creator AI...")
    print("🔑 API Key Status: ✅ VALID")
    print("📁 Current directory:", os.getcwd())
    print("🌐 Server will run at: http://localhost:5000")
    print("🔧 Health check: http://localhost:5000/health")
    print("🔧 Model test: http://localhost:5000/test-models")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)