from flask import Flask, render_template, request, redirect
import csv
from datetime import date

app = Flask(__name__)

dati = []
#_____________________________________________________________________________________
# Funkcija, kas saglabā ievadītos datus csv failā 
def saglabat():
    with open('dati.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["tips", "summa", "apraksts", "datums"])  
        for ier in dati:
            writer.writerow([
                ier["tips"],   
                ier["summa"],
                ier["apraksts"],
                ier["datums"]
            ])

#_____________________________________________________________________________________
# Funkcija, kas ielādē csv
def ieladet():
    try:
        with open('dati.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # izlaiž header

            for row in reader:
                if len(row) < 4: 
                    continue

                dati.append({
                    "tips": row[0],
                    "summa": float(row[1]),
                    "apraksts": row[2],
                    "datums": row[3]
                })
    except FileNotFoundError:
        pass

# ielādē datus startā
ieladet()

#_____________________________________________________________________________________
# Galvenā lapa 
@app.route('/')
def index():
    bilance = 0

    for ier in dati:
        if ier["tips"] == "Ienākums":
            bilance += ier["summa"]
        else:
            bilance -= ier["summa"]

    ienakumi = [x for x in dati if x["tips"] == "Ienākums"]
    izdevumi = [x for x in dati if x["tips"] == "Izdevums"]

    return render_template(
        "index.html",
        dati=dati,
        bilance=bilance,
        ienakumi=ienakumi,
        izdevumi=izdevumi
    )

#_____________________________________________________________________________________
# Pievieno ierakstu 
@app.route('/pievienot', methods=['POST'])
def pievienot():
    tips = request.form['tips']
    summa = request.form['summa']
    apraksts = request.form['apraksts']

    try:
        summa_skaitlis = float(summa)

        if summa_skaitlis <= 0 or apraksts.strip() == "":  # ✅ uzlabota validācija
            return redirect('/')

        ieraksts = {
            "tips": tips,
            "summa": summa_skaitlis,
            "apraksts": apraksts,
            "datums": date.today()
        }

        dati.append(ieraksts)
        saglabat()

    except ValueError:
        print("Kļūda: ievadi skaitli!")

    return redirect('/')

#_____________________________________________________________________________________
# Dzēš ierakstus
@app.route('/dzest/<int:index>')
def dzest(index):
    if index < len(dati):
        dati.pop(index)
        saglabat()

    return redirect('/')

#_____________________________________________________________________________________
# Ienākumu funkcija 
@app.route('/ienakumi')
def ienakumi_lapa():
    ien = [x for x in dati if x["tips"] == "Ienākums"]
    return render_template("index.html", dati=ien, bilance=0, ienakumi=ien, izdevumi=[])

#_____________________________________________________________________________________
# Izdevumu funkcija
@app.route('/izdevumi')
def izdevumi_lapa():
    izd = [x for x in dati if x["tips"] == "Izdevums"]
    return render_template("index.html", dati=izd, bilance=0, ienakumi=[], izdevumi=izd)

#_____________________________________________________________________________________
# Papildu lapa bilance
@app.route('/bilance')
def bilance_lapa():
    bilance = sum(
        x["summa"] if x["tips"] == "Ienākums" else -x["summa"]
        for x in dati
    )
    return f"<h1>Bilance: {bilance} €</h1>"

#_____________________________________________________________________________________
# Sākt
if __name__ == '__main__':
    app.run(debug=True)