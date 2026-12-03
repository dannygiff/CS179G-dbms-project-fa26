from flask import Flask, render_template

app = Flask(__name__, static_url_path="/static")

from rq2 import rq2_page_inner
from rq3 import rq3_page_inner


@app.route("/")
def homepage():
    return render_template("homepage.html")


@app.route("/rq3")
def rq3_page():
    return rq3_page_inner()


@app.route("/rq2")
def rq2_page():
    return rq2_page_inner()
