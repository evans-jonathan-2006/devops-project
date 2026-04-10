from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Health & Nutrition Calculator</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(15px);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px;
            padding: 40px;
            width: 100%;
            max-width: 500px;
            color: white;
            box-shadow: 0 20px 60px rgba(0,0,0,0.4);
        }
        h1 { text-align: center; font-size: 1.8rem; margin-bottom: 8px; color: #00d4ff; }
        .subtitle { text-align: center; color: #aaa; margin-bottom: 30px; font-size: 0.9rem; }
        label { display: block; margin-bottom: 6px; font-size: 0.85rem; color: #ccc; }
        input, select {
            width: 100%;
            padding: 12px 16px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.15);
            background: rgba(255,255,255,0.08);
            color: white;
            font-size: 1rem;
            margin-bottom: 18px;
            outline: none;
            transition: border 0.3s;
        }
        input:focus, select:focus { border-color: #00d4ff; }
        select option { background: #203a43; color: white; }
        button {
            width: 100%;
            padding: 14px;
            border-radius: 10px;
            border: none;
            background: linear-gradient(135deg, #00d4ff, #0099cc);
            color: white;
            font-size: 1.1rem;
            font-weight: bold;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(0,212,255,0.4); }
        .result {
            margin-top: 28px;
            background: rgba(0,212,255,0.08);
            border: 1px solid rgba(0,212,255,0.3);
            border-radius: 14px;
            padding: 24px;
            display: none;
        }
        .result h2 { color: #00d4ff; margin-bottom: 16px; font-size: 1.1rem; }
        .stat {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px solid rgba(255,255,255,0.07);
        }
        .stat:last-child { border-bottom: none; }
        .stat-label { color: #aaa; font-size: 0.9rem; }
        .stat-value { font-size: 1.2rem; font-weight: bold; color: #fff; }
        .stat-value span { font-size: 0.75rem; color: #00d4ff; margin-left: 4px; }
        .bmi-bar-wrap { margin-top: 16px; }
        .bmi-bar-bg {
            height: 10px; border-radius: 10px;
            background: linear-gradient(to right, #3498db, #2ecc71, #f39c12, #e74c3c);
            position: relative; margin-top: 8px;
        }
        .bmi-pointer {
            position: absolute; top: -5px;
            width: 20px; height: 20px;
            background: white; border-radius: 50%;
            transform: translateX(-50%);
            box-shadow: 0 0 8px rgba(0,0,0,0.5);
            transition: left 0.5s;
        }
        .bmi-labels { display: flex; justify-content: space-between; font-size: 0.7rem; color: #aaa; margin-top: 6px; }
    </style>
</head>
<body>
<div class="card">
    <h1>🥗 Nutrition Calculator</h1>
    <p class="subtitle">Get your daily calorie & protein needs</p>

    <label>Age (years)</label>
    <input type="number" id="age" placeholder="e.g. 21" min="1" max="120">

    <label>Weight (kg)</label>
    <input type="number" id="weight" placeholder="e.g. 65" min="1">

    <label>Height (cm)</label>
    <input type="number" id="height" placeholder="e.g. 170" min="1">

    <label>Gender</label>
    <select id="gender">
        <option value="male">Male</option>
        <option value="female">Female</option>
    </select>

    <label>Activity Level</label>
    <select id="activity">
        <option value="1.2">Sedentary (little/no exercise)</option>
        <option value="1.375">Lightly Active (1-3 days/week)</option>
        <option value="1.55">Moderately Active (3-5 days/week)</option>
        <option value="1.725">Very Active (6-7 days/week)</option>
        <option value="1.9">Extra Active (athlete/hard labor)</option>
    </select>

    <label>Goal</label>
    <select id="goal">
        <option value="maintain">Maintain Weight</option>
        <option value="lose">Lose Weight</option>
        <option value="gain">Gain Muscle</option>
    </select>

    <button onclick="calculate()">Calculate My Nutrition 🚀</button>

    <div class="result" id="result">
        <h2>📊 Your Daily Nutrition Plan</h2>
        <div class="stat">
            <span class="stat-label">BMI</span>
            <span class="stat-value" id="bmi-val">--<span>kg/m²</span></span>
        </div>
        <div class="stat">
            <span class="stat-label">BMI Status</span>
            <span class="stat-value" id="bmi-status">--</span>
        </div>
        <div class="stat">
            <span class="stat-label">Daily Calories</span>
            <span class="stat-value" id="calories">--<span>kcal</span></span>
        </div>
        <div class="stat">
            <span class="stat-label">Daily Protein</span>
            <span class="stat-value" id="protein">--<span>g</span></span>
        </div>
        <div class="stat">
            <span class="stat-label">Daily Carbs</span>
            <span class="stat-value" id="carbs">--<span>g</span></span>
        </div>
        <div class="stat">
            <span class="stat-label">Daily Fats</span>
            <span class="stat-value" id="fats">--<span>g</span></span>
        </div>
        <div class="bmi-bar-wrap">
            <div style="font-size:0.8rem;color:#aaa;">BMI Scale</div>
            <div class="bmi-bar-bg">
                <div class="bmi-pointer" id="bmi-pointer" style="left:0%"></div>
            </div>
            <div class="bmi-labels">
                <span>Underweight</span><span>Normal</span><span>Overweight</span><span>Obese</span>
            </div>
        </div>
    </div>
</div>

<script>
function calculate() {
    const age = parseFloat(document.getElementById('age').value);
    const weight = parseFloat(document.getElementById('weight').value);
    const height = parseFloat(document.getElementById('height').value);
    const gender = document.getElementById('gender').value;
    const activity = parseFloat(document.getElementById('activity').value);
    const goal = document.getElementById('goal').value;

    if (!age || !weight || !height) { alert('Please fill all fields!'); return; }

    // BMR (Mifflin-St Jeor)
    let bmr = gender === 'male'
        ? 10 * weight + 6.25 * height - 5 * age + 5
        : 10 * weight + 6.25 * height - 5 * age - 161;

    let calories = Math.round(bmr * activity);
    if (goal === 'lose') calories -= 500;
    if (goal === 'gain') calories += 300;

    // Protein: 1.6-2.2g/kg for muscle, 0.8g/kg maintain
    let protein = goal === 'gain' ? Math.round(weight * 2.0)
                : goal === 'lose' ? Math.round(weight * 1.8)
                : Math.round(weight * 1.2);

    let fats = Math.round((calories * 0.25) / 9);
    let carbs = Math.round((calories - protein * 4 - fats * 9) / 4);

    // BMI
    let bmi = (weight / ((height / 100) ** 2)).toFixed(1);
    let status = bmi < 18.5 ? '🔵 Underweight' : bmi < 25 ? '🟢 Normal' : bmi < 30 ? '🟡 Overweight' : '🔴 Obese';

    // BMI pointer position (scale 10-40)
    let pct = Math.min(Math.max(((bmi - 10) / 30) * 100, 0), 100);

    document.getElementById('bmi-val').innerHTML = bmi + '<span>kg/m²</span>';
    document.getElementById('bmi-status').innerText = status;
    document.getElementById('calories').innerHTML = calories + '<span>kcal</span>';
    document.getElementById('protein').innerHTML = protein + '<span>g</span>';
    document.getElementById('carbs').innerHTML = carbs + '<span>g</span>';
    document.getElementById('fats').innerHTML = fats + '<span>g</span>';
    document.getElementById('bmi-pointer').style.left = pct + '%';

    const res = document.getElementById('result');
    res.style.display = 'block';
    res.scrollIntoView({ behavior: 'smooth' });
}
</script>
</body>
</html>
'''

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/health")
def health():
    return {"status": "healthy", "version": "1.0"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)