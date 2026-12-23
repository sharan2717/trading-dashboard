from datetime import datetime, timezone
from threading import Lock

from flask import Flask, Response, redirect, render_template, url_for
from plotly.io import to_json
from plotly.offline import get_plotlyjs

import config
import market
from charts import create_chart


def create_app(active_symbols):
    app = Flask(__name__)
    lock = Lock()
    plotly_js = get_plotlyjs()

    @app.get("/")
    def home():
        return redirect(url_for("dashboard"))

    @app.get("/dashboard/")
    def dashboard():
        return render_template(
            "index.html",
            settings=config,
            active=active_symbols,
            feeds=[config.VIDEO_FEED_1, config.VIDEO_FEED_2],
        )

    @app.get("/dashboard/plotly.js")
    def plotly():
        return Response(plotly_js, mimetype="application/javascript")

    @app.get("/dashboard/data")
    def data():
        try:
            with lock:
                market.check_connection()
                figures = [create_chart(symbol) for symbol in active_symbols]
            payload = dict(
                figures=figures,
                updated=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            )
            return Response(
                to_json(payload, validate=False), mimetype="application/json"
            )
        except Exception:
            app.logger.exception("Dashboard refresh failed")
            return {"error": "Unable to refresh MT5 data"}, 503

    return app


if __name__ == "__main__":
    market.connect_mt5()
    try:
        app = create_app(market.initialize_symbols())
        print("Dashboard: http://127.0.0.1:8050/dashboard/")
        app.run(host="127.0.0.1", port=8050, debug=False, use_reloader=False)
    finally:
        market.disconnect()
