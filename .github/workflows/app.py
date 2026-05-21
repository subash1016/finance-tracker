from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import pandas as pd
import random

app = Flask(__name__)
CORS(app)

expenses = []

# =========================
# FRONTEND HTML
# =========================

HTML_PAGE = '''

<!DOCTYPE html>
<html>
<head>
    <title>Personal Finance Tracker</title>

    <style>

        body{
            font-family: Arial;
            background:#f4f4f4;
            margin:0;
            padding:0;
        }

        .container{
            width:500px;
            margin:40px auto;
            background:white;
            padding:25px;
            border-radius:10px;
            box-shadow:0px 0px 10px gray;
        }

        h1{
            text-align:center;
            color:#333;
        }

        input, select{
            width:100%;
            padding:10px;
            margin-top:10px;
            border-radius:5px;
            border:1px solid #ccc;
        }

        button{
            width:100%;
            padding:12px;
            margin-top:15px;
            background:#007bff;
            color:white;
            border:none;
            border-radius:5px;
            cursor:pointer;
            font-size:16px;
        }

        button:hover{
            background:#0056b3;
        }

        .expense-item{
            background:#f9f9f9;
            padding:10px;
            margin-top:10px;
            border-radius:5px;
            border-left:5px solid #007bff;
        }

        .insight-box{
            margin-top:20px;
            background:#e8f5e9;
            padding:15px;
            border-radius:5px;
        }

    </style>

</head>

<body>

<div class="container">

    <h1>Personal Finance Tracker</h1>

    <input type="text" id="title" placeholder="Expense Title">

    <input type="number" id="amount" placeholder="Expense Amount">

    <select id="category">

        <option value="Food">Food</option>
        <option value="Travel">Travel</option>
        <option value="Shopping">Shopping</option>
        <option value="Bills">Bills</option>
        <option value="Entertainment">Entertainment</option>

    </select>

    <button onclick="addExpense()">Add Expense</button>

    <button onclick="loadExpenses()">View Expenses</button>

    <button onclick="getInsights()">AI Insights</button>

    <div id="expenseList"></div>

    <div class="insight-box" id="insightBox"></div>

</div>

<script>

async function addExpense(){

    const title = document.getElementById("title").value;
    const amount = document.getElementById("amount").value;
    const category = document.getElementById("category").value;

    if(title === "" || amount === ""){

        alert("Please fill all fields");
        return;
    }

    const response = await fetch('/add_expense', {

        method:'POST',

        headers:{
            'Content-Type':'application/json'
        },

        body:JSON.stringify({
            title:title,
            amount:Number(amount),
            category:category
        })

    });

    const data = await response.json();

    alert(data.message);

    document.getElementById("title").value = "";
    document.getElementById("amount").value = "";

    loadExpenses();
}

async function loadExpenses(){

    const response = await fetch('/get_expenses');

    const data = await response.json();

    const expenseList = document.getElementById("expenseList");

    expenseList.innerHTML = "";

    data.forEach(expense => {

        expenseList.innerHTML += `

            <div class="expense-item">

                <strong>${expense.title}</strong><br>

                Amount: ₹${expense.amount}<br>

                Category: ${expense.category}

            </div>

        `;

    });

}

async function getInsights(){

    const response = await fetch('/ai_insights');

    const data = await response.json();

    document.getElementById("insightBox").innerHTML = `

        <h3>AI Expense Insights</h3>

        <p><strong>Total Expense:</strong> ₹${data.total_expense}</p>

        <p><strong>Highest Spending Category:</strong> ${data.highest_spending_category}</p>

        <p><strong>Suggestion:</strong> ${data.suggestion}</p>

    `;
}

</script>

</body>
</html>

'''

# =========================
# HOME PAGE
# =========================

@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

# =========================
# ADD EXPENSE
# =========================

@app.route('/add_expense', methods=['POST'])
def add_expense():

    data = request.get_json()

    expense = {
        "title": data['title'],
        "amount": data['amount'],
        "category": data['category']
    }

    expenses.append(expense)

    return jsonify({
        "message":"Expense Added Successfully"
    })

# =========================
# GET EXPENSES
# =========================

@app.route('/get_expenses')
def get_expenses():

    return jsonify(expenses)

# =========================
# AI INSIGHTS
# =========================

@app.route('/ai_insights')
def ai_insights():

    if len(expenses) == 0:

        return jsonify({
            "total_expense":0,
            "highest_spending_category":"None",
            "suggestion":"Add expenses first"
        })

    df = pd.DataFrame(expenses)

    total = df['amount'].sum()

    highest = df.groupby('category')['amount'].sum().idxmax()

    # Random AI Suggestions
    suggestions = [

        f"You are spending too much on {highest}. Try setting a weekly budget.",

        f"Your highest spending is in {highest}. Consider reducing unnecessary purchases.",

        f"Smart Saving Tip: Reduce {highest} expenses by 10% this month.",

        f"Financial Insight: {highest} is consuming most of your budget.",

        f"AI Recommendation: Track your {highest} expenses daily for better savings.",

        f"You can improve savings by limiting {highest} spending.",

        f"Monthly analysis shows high spending in {highest}.",

        f"AI detected overspending patterns in {highest}.",

        f"Your expenses are balanced, but {highest} spending can still be optimized.",

        f"Budget Alert: Frequent {highest} transactions detected."

    ]

    random_suggestion = random.choice(suggestions)

    return jsonify({

        "total_expense": int(total),

        "highest_spending_category": highest,

        "suggestion": random_suggestion

    })

# =========================
# RUN APPLICATION
# =========================

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)