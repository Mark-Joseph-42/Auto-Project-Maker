from flask import Flask, render_template
from engine import TradingEngine

app = Flask(__name__)

# Initialize the trading engine (RL agent integration and XAI logic)
engine = TradingEngine()

@app.route("/")
def index():
    """Renders the main dashboard page."""
    # Fetch data and explanations from the engine
    data = engine.get_dashboard_data()
    return render_template("index.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)