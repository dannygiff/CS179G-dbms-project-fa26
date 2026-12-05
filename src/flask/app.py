from flask import Flask, render_template

app = Flask(__name__, static_url_path="/static")

from rq3 import rq3_page_inner
from rq4 import rq4_page_inner


@app.route("/")
def homepage():
    return render_template("homepage.html")


@app.route("/rq3")
def rq3_page():
    return rq3_page_inner()


@app.route("/rq4")
def rq4_page():
    return rq4_page_inner()
