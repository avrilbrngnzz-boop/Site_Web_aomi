
from flask import Flask, render_template

app = Flask(__name__)

# Liste des tenu

tenus = [
    {
        "nom": "Tenu 1",
        "prix": 29.99,
        "image": "tenu 1.png"
    },
    {
        "nom": "Tenu 2",
        "prix": 39.99,
        "image": "tenu 2.png"
    },
    {
        "nom": "Tenu 3",
        "prix": 49.99,
        "image": "tenu3.png"
    }
]

vetements = [
    {
        "nom": "haut 1",
        "prix": 29.99,
        "image": "haut1.png"
    },
    {
        "nom": "haut2",
        "prix": 39.99,
        "image": "haut2.png"
    },
    {
        "nom": "haut3",
        "prix": 49.99,
        "image": "haut3.png"
    },
    {
        "nom": "bas 1",
        "prix": 29.99,
        "image": "bas1.png"
    },
    {
        "nom": "bas2",
        "prix": 39.99,
        "image": "bas2.png"
    },
    {
        "nom": "bas3",
        "prix": 49.99,
        "image": "bas3.png"
    }
]

#Route pour aller à accueil / index.html
@app.route("/")
def accueil():
    return render_template("index.html", tenus=tenus)


@app.route("/details")
def details():
    return render_template("details.html", vetements=vetements)


if __name__ == "__main__":
    app.run(debug=True)
