from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import re

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/get_plan', methods=['POST'])
def get_plan():
    try:
        data = request.get_json()
        name = data.get('name')
        age = int(data.get('age'))
        height = float(data.get('height'))
        weight = float(data.get('weight'))
        activity = data.get('activity')
        goal = data.get('goal')

        bmi = round(weight / ((height / 100) ** 2), 1)
        bmr = 10 * weight + 6.25 * height - 5 * age + 5

        activity_multipliers = {
            'sedentary': 1.2,
            'light': 1.375,
            'moderate': 1.55,
            'active': 1.725
        }
        multiplier = activity_multipliers.get(activity, 1.2)
        calories = bmr * multiplier

        calories_maintain = round(calories)
        calories_lose = round(calories - 500)
        calories_gain = round(calories + 500)

        if goal == 'lose':
            plan = """
- Focus on portion control and avoid sugary drinks.
- Eat plenty of vegetables, lean proteins, and whole grains.
- Limit high-calorie snacks and processed foods.
- Choose healthy cooking methods (grilling, steaming).
- Stay active: aim for at least 30–45 minutes of exercise daily.
Goal: Lose weight.
"""
        elif goal == 'gain':
            plan = """
- Increase your calorie intake with healthy foods.
- Add extra snacks: nuts, seeds, cheese, or yogurt.
- Include more whole grains, starchy vegetables, and lean proteins.
- Strength training exercises can help build muscle mass.
- Avoid filling up on junk food; focus on nutrient-dense options.
Goal: Gain weight.
"""
        else:  # maintain
            plan = """
- Eat a balanced diet with a variety of foods from all groups.
- Maintain regular meal times and portion sizes.
- Include fruits, vegetables, whole grains, lean proteins, and healthy fats.
- Stay hydrated and keep up with regular physical activity.
Goal: Maintain weight.
"""

        return jsonify({
            'bmi': bmi,
            'calories_maintain': calories_maintain,
            'calories_lose': calories_lose,
            'calories_gain': calories_gain,
            'plan': plan.strip()
        })
    except Exception as e:
        print("Error in /get_plan:", e)
        return jsonify({'error': 'Invalid input or server error'}), 400


@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').lower().strip()

        responses = {
            r'protein': "Great protein sources include eggs, chicken, fish, beans, lentils, tofu, and Greek yogurt.",
            r'carb|carbohydrate': "Healthy carbs include whole grains (brown rice, oats, quinoa), fruits, starchy vegetables, and legumes.",
            r'food.*take|diet.*follow|what.*eat': "Aim for a balanced diet: plenty of vegetables, fruits, whole grains, lean proteins, and healthy fats.",
            r'fat': "Healthy fats come from avocados, nuts, seeds, olive oil, and fatty fish like salmon.",
            r'fiber': "Fiber-rich foods include whole grains, fruits, vegetables, beans, and lentils.",
            r'water|hydration': "Drink at least 8 cups (2 liters) of water daily. More if you exercise or it's hot.",
            r'avoid|unhealthy food|bad food|not eat|junk food|sugar|trans fat': "Try to avoid sugary drinks, sweets, fried foods, processed snacks, foods high in trans fats, and excessive salt. Limit fast food, packaged baked goods, and sodas.",
            r'list.*healthy.*unhealthy|healthy.*unhealthy.*food|good.*bad.*food': (
                "<strong>Healthy foods:</strong> fruits, vegetables, whole grains, lean meats, fish, beans, lentils, nuts, seeds, low-fat dairy.<br>"
                "<strong>Unhealthy foods:</strong> sugary drinks, candies, pastries, chips, fried foods, processed meats, fast food, foods high in trans fats and added sugars."
            ),
            r'superfood|superfoods': "Superfoods include blueberries, kale, salmon, nuts, seeds, and green tea — rich in antioxidants and nutrients.",
            r'snack.*weight loss': "Best snacks for weight loss: nuts (in moderation), Greek yogurt, fresh fruits, veggie sticks with hummus, and air-popped popcorn.",
            r'post[- ]?workout': "Post-workout nutrition: combine protein and carbs, like a smoothie with protein powder and banana or chicken with rice.",
            r'breakfast ideas': "Healthy breakfasts: oatmeal with berries, eggs and avocado toast, smoothies with spinach and protein, or whole-grain cereal with milk.",
            r'energy|boost energy': "Foods to increase energy: bananas, nuts, whole grains, dark chocolate, and plenty of water.",
            r'nutrient timing': "Nutrient timing: eat protein and carbs before and after workouts to optimize performance and recovery."
        }

        answer = "Sorry, I don't have an answer for that. Please ask about protein, carbs, fats, fiber, hydration, foods to avoid, or healthy/unhealthy foods!"

        for pattern, resp in responses.items():
            if re.search(pattern, user_message):
                answer = resp
                break

        return jsonify({'reply': answer})
    except Exception as e:
        print("Error in /chat:", e)
        return jsonify({'reply': "Sorry, something went wrong. Please try again."}), 400


if __name__ == '__main__':
    app.run(debug=True)
