from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'YOUR_API_KEY_HERE')
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash-exp')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/test', methods=['GET'])
def test_api():
    """Test if the Gemini API is working"""
    try:
        response = model.generate_content("Say 'API is working!'")
        return jsonify({
            'success': True,
            'message': response.text
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/recommend', methods=['POST'])
def get_recommendations():
    """Get AI-powered coffee recommendations"""
    try:
        data = request.json
        preferences = data.get('preferences', {})

        prompt = f"""You are a friendly Starbucks coffee expert helping customers discover new drinks.

Customer preferences:
- Experience Level: {preferences.get('experience', 'Not specified')}
- Current Mood: {preferences.get('mood', 'Not specified')}
- Dietary Restrictions: {preferences.get('avoid', 'None')}
- Taste Preferences: {preferences.get('tastePref', 'Open to suggestions')}
- Curiosities: {preferences.get('curiosity', 'Surprise me')}

Please suggest 2 unique Starbucks drinks they might enjoy but haven't tried yet. Include customization options.

Respond in this exact JSON format (no markdown, just pure JSON):
{{
  "recommendations": [
    {{
      "name": "First drink name",
      "baseDescription": "What this drink is (1-2 sentences)",
      "customizations": ["option 1", "option 2", "option 3", "option 4"],
      "whyYoullLoveIt": "Why this matches their preferences (2-3 sentences)",
      "uniqueFactor": "What makes this drink special (1-2 sentences)"
    }},
    {{
      "name": "Second drink name",
      "baseDescription": "What this drink is (1-2 sentences)",
      "customizations": ["option 1", "option 2", "option 3", "option 4"],
      "whyYoullLoveIt": "Why this matches their preferences (2-3 sentences)",
      "uniqueFactor": "What makes this drink special (1-2 sentences)"
    }}
  ]
}}"""

        response = model.generate_content(prompt)
        response_text = response.text.strip()

        # Remove markdown code blocks if present
        if response_text.startswith('```'):
            response_text = response_text.split('```')[1]
            if response_text.startswith('json'):
                response_text = response_text[4:]

        # Parse JSON response
        recommendations = json.loads(response_text)

        return jsonify({
            'success': True,
            'data': recommendations
        })

    except json.JSONDecodeError as e:
        # Fallback to demo recommendations
        return jsonify({
            'success': True,
            'data': generate_fallback_recommendations(preferences),
            'note': 'Using fallback recommendations due to parsing error'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/demo', methods=['POST'])
def demo_recommendations():
    """Get demo recommendations without using AI"""
    try:
        data = request.json
        preferences = data.get('preferences', {})
        recommendations = generate_fallback_recommendations(preferences)

        return jsonify({
            'success': True,
            'data': recommendations,
            'demo': True
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def generate_fallback_recommendations(preferences):
    """Generate smart recommendations based on preferences"""
    experience = preferences.get('experience', 'casual')
    mood = preferences.get('mood', 'surprise')
    avoid = preferences.get('avoid', 'none')

    experience_drinks = {
        'newbie': [
            {
                'name': 'Vanilla Sweet Cream Cold Brew',
                'baseDescription': 'Smooth cold brew coffee with a silky cascade of vanilla sweet cream.',
                'customizations': ['Add caramel drizzle', 'Try with oat milk', 'Extra vanilla', 'Light ice'],
                'whyYoullLoveIt': 'Perfect for coffee beginners - the sweet cream balances the coffee flavor beautifully, making it approachable yet sophisticated.',
                'uniqueFactor': 'The cascading effect of the cream creates a beautiful visual experience before stirring.'
            },
            {
                'name': 'Caramel Macchiato',
                'baseDescription': 'Freshly steamed milk with vanilla syrup, espresso, and caramel drizzle.',
                'customizations': ['Extra caramel', 'Coconut milk', 'Add cinnamon', 'Iced version'],
                'whyYoullLoveIt': 'The vanilla and caramel create a dessert-like sweetness that makes coffee feel like a treat.',
                'uniqueFactor': 'Layered construction means every sip offers a different flavor combination.'
            }
        ],
        'casual': [
            {
                'name': 'Brown Sugar Oatmilk Shaken Espresso',
                'baseDescription': 'Blonde espresso shaken with brown sugar and ice, topped with oat milk.',
                'customizations': ['Extra brown sugar', 'Add cinnamon', 'Almond milk alternative', 'Extra shot'],
                'whyYoullLoveIt': 'The brown sugar adds a caramel-like depth without being overly sweet, and the shake creates a frothy texture.',
                'uniqueFactor': 'The layered look is Instagram-worthy, and the flavor profile is more complex than standard sweetened coffee.'
            },
            {
                'name': 'Iced Chai Tea Latte',
                'baseDescription': 'Black tea infused with cinnamon, clove, and spices combined with milk.',
                'customizations': ['Add espresso shot (dirty chai)', 'Oat milk', 'Extra pump chai', 'Light ice'],
                'whyYoullLoveIt': 'Spicy and sweet with a comforting warmth from the spices, perfect for trying something beyond plain coffee.',
                'uniqueFactor': 'Can be customized with an espresso shot for a "dirty chai" - best of both worlds.'
            }
        ],
        'explorer': [
            {
                'name': 'Iced Matcha Lemonade',
                'baseDescription': 'Premium matcha green tea shaken with lemonade over ice.',
                'customizations': ['Add liquid cane sugar', 'Light lemonade', 'Extra matcha', 'Coconut milk foam'],
                'whyYoullLoveIt': 'The earthy matcha paired with tart lemonade creates a refreshing, energizing drink unlike anything else.',
                'uniqueFactor': 'This unique East-meets-West combo is both refreshing and provides sustained energy from matcha.'
            },
            {
                'name': 'Honey Almondmilk Flat White',
                'baseDescription': 'Bold ristretto shots with steamed almond milk and a hint of honey.',
                'customizations': ['Extra honey blend', 'Oat milk instead', 'Extra shot', 'Add cinnamon'],
                'whyYoullLoveIt': 'The natural sweetness from honey complements the nutty almond milk for a sophisticated, not-too-sweet experience.',
                'uniqueFactor': 'Ristretto shots are more concentrated and sweeter than regular espresso, perfect for milk drinks.'
            }
        ],
        'adventurous': [
            {
                'name': 'Lavender Oat Milk Latte',
                'baseDescription': 'Espresso with lavender syrup and creamy oat milk, finished with honey.',
                'customizations': ['Light lavender', 'Add vanilla', 'Extra honey', 'Served iced'],
                'whyYoullLoveIt': 'Floral notes create a calming, sophisticated flavor that transforms coffee into an elegant experience.',
                'uniqueFactor': 'Lavender is surprisingly complementary to coffee, creating a café-level artisanal drink.'
            },
            {
                'name': 'Iced Pistachio Latte with Salted Cream',
                'baseDescription': 'Espresso with pistachio sauce, milk, and salted sweet cream foam.',
                'customizations': ['Extra pistachio', 'Oat milk', 'Brown butter topping', 'Light salt'],
                'whyYoullLoveIt': 'The nutty pistachio with a hint of salt creates a complex, indulgent flavor profile that\'s both sweet and savory.',
                'uniqueFactor': 'The salted cream adds an unexpected gourmet twist that elevates the entire drink.'
            }
        ]
    }

    drinks = experience_drinks.get(experience, experience_drinks['casual'])

    # Adjust for dietary restrictions
    for drink in drinks:
        if avoid == 'dairy':
            drink['customizations'] = [c.replace('milk', 'oat milk') for c in drink['customizations']]
            drink['customizations'].append('100% dairy-free')
        elif avoid == 'caffeine':
            drink['customizations'].append('Request decaf')
            drink['name'] = 'Decaf ' + drink['name']
        elif avoid == 'sugar':
            drink['customizations'].append('Sugar-free syrups')
            drink['customizations'].append('Unsweetened')

    return {'recommendations': drinks}


if __name__ == '__main__':
    app.run(debug=True, port=5000)