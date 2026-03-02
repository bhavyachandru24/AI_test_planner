from flask import Flask, render_template, request
from google import genai
from dotenv import load_dotenv
import os
import re

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=GEMINI_API_KEY)

app = Flask(__name__)

def validate_budget(response_text, budget):
    match = re.search(r"Total.*?(\d+)", response_text)
    if match:
        total = int(match.group(1))
        if total > budget:
            return False
    return True

def generate_travel_plan(budget, days, destination, travel_type, people):

    prompt = f"""
    You are a budget-friendly AI Travel Planner.

User Details:
Total Budget: ₹{budget}
Days: {days}
Destination: {destination}
Travel Type: {travel_type}
Number of People: {people}

Important Rules:
1. The total budget is a shared group budget.
2. Do NOT calculate per-person cost.
3. Plan expenses collectively for the entire group.
4. Allocate the total budget into:
   - Hotel
   - Transport
   - Food
   - Activities
   (Adjust allocation based on travel type.)
5. Distribute expenses across {days} days.
6. Ensure the TOTAL cost NEVER exceeds ₹{budget}.
7. If exceeding, reduce hotel or activity cost.
8. Suggest realistic hotels name with location, transport options, food places, and activities in {destination} that are near to the hotel rooms.
9. Keep the plan practical and budget-appropriate.
10. Do NOT add extra explanation outside the required format.
11. Suggest hotels with good ratings and affordable prices along with their name.
12. Also suggest transport options with their name and price.
13. Suggest food places with their name and price.
14. Suggest activities with their name and price.
15. Provide a day-wise itinerary with morning, afternoon, and evening activities.
16. Give me a clear and point-wise breakdown of the budget allocation for each category and the day-wise itinerary.
17. I need all the sugesstions separately. Don't mix the suggestion with iterary.
18. Don;t give the output in paragraph format. I want it to be mentioned in points.And also clear space and separation between each point and category.
19.Make it more structured and organized. Don't give the output in a messy way. I want it to be in a very clean and organized way.
20. Make the headings bold and clear for each category and day-wise itinerary.

Return output STRICTLY in this structured format:

Return the Budget Summary as a clean HTML table using <table>, <tr>, <th>, and <td> tags.

The table must contain:
- Category
- Total Cost (₹)
- TOTAL row in bold
- Remaining row

Do NOT use markdown table format.
Only use valid HTML.

SUGGESTIONS

Hotels:
Transport:
Food:
Activities:

Give it along with the price and location.

DAY-WISE ITINERARY

Day 1:
Morning:
Afternoon:
Evening:
Stay:

Day 2:
Morning:
Afternoon:
Evening:
Stay:

(Continue for all {days} days.)
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"temperature": 0.2}
        )

        result = response.text

        if not validate_budget(result, budget):
            return " Budget exceeded. Please increase budget or reduce days."

        return result

    except Exception as e:
        return f"Error generating plan: {str(e)}"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    try:
        budget = int(request.form["budget"])
        days = int(request.form["days"])
        people = int(request.form["people"])
        destination = request.form["destination"]
        travel_type = request.form["travel_type"]

        if budget <= 0 or days <= 0 or people <= 0:
            return render_template("result.html",
                                   result="Invalid input values. Please enter positive numbers.")

        result = generate_travel_plan(budget, days, destination, travel_type, people)

        return render_template("result.html", result=result)

    except Exception as e:
        return render_template("result.html",
                               result=f"Error processing request: {str(e)}")

if __name__ == "__main__":
    app.run(debug=True)