from flask import Flask, render_template
from dotenv import load_dotenv
from flask import Flask, render_template, url_for, request

app = Flask(__name__, static_url_path="/static")


from rq1 import rq1_page_inner
from rq2 import rq2_page_inner
from rq3 import rq3_page_inner
from rq4 import rq4_page_inner
from rq6 import rq6_page_inner
from rq7 import rq7_page_inner


@app.route("/")
def homepage():
    return render_template("homepage.html")

@app.route("/rq1")
def rq1_page():
    return rq1_page_inner()

@app.route("/rq2")
def rq2_page():
    return rq2_page_inner()

@app.route("/rq3")
def rq3_page():
    return rq3_page_inner()

@app.route("/rq4")
def rq4_page():
    return rq4_page_inner()

@app.route("/rq6", methods = ['POST'])
def rq6_page():
    return rq6_page_inner()

@app.route("/rq7")
def rq7_page():
    return rq7_page_inner()
