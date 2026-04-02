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
        writer.writerow(["tips", "summa", "apraksts", "datums"])  #pirmā rinda (kolonnu nosaukumi)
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
        with open('dati.csv', 'r', encoding='utf-8') as f: # Atver failu "dati.csv" lasīšanas režīmā (r)
            reader = csv.reader(f) # Izveido lasītāju, kas nolasa csv failu pa rindām
            next(reader)  # Izlaiž header

            for row in reader: 
                if len(row) < 4: # Pārbauda, vai rindā ir pietiekami daudz datu (vismaz 4 kolonnas).
                    continue

                dati.append({ # Pievieno jaunu ierakstu sarakstam "dati"
                    "tips": row[0],
                    "summa": float(row[1]), # Summa, pārveidota par skaitli (float).
                    "apraksts": row[2],
                    "datums": row[3]
                })
    except FileNotFoundError: # Ja fails dati.csv neeksistē
        pass

# ielādē datus startā
ieladet()

#_____________________________________________________________________________________
# Galvenā lapa 
@app.route('/') # Funkcija tiks izpildīta, kad lietotājs atver galveno lapu
def index():
    bilance = 0 # Mainīgais "bilance"

    for ier in dati:
        if ier["tips"] == "Ienākums":
            bilance += ier["summa"] # Ja ieraksts ir ienākums, pieskaita summu bilancei
        else:
            bilance -= ier["summa"] # Ja ieraksts ir izdevums, atņem summu bilancei

    ienakumi = [x for x in dati if x["tips"] == "Ienākums"] # Izveido jaunu sarakstu tikai ar ienākumiem.
    izdevumi = [x for x in dati if x["tips"] == "Izdevums"] # Izveido jaunu sarakstu tikai ar izdevumiem.

    return render_template( # Atgriež HTML lapu, kas tiks parādīta lietotājam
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

        if summa_skaitlis <= 0 or apraksts.strip() == "":  # Pārbauda, vai summa ir lielāka par 0, vai apraksts nav tukšs
            return redirect('/') # Ja dati nav derīgi, atgriežas uz galveno lapu

        ieraksts = {
            "tips": tips, # Saglabā tipu
            "summa": summa_skaitlis, # Saglabā summu
            "apraksts": apraksts, # Saglabā aprakstu
            "datums": date.today() # Pievieno šodienas datumu
        }

        dati.append(ieraksts) # Pievieno ierakstu sarakstam
        saglabat() # Saglabā visus datus CSV failā

    except ValueError:
        print("Kļūda: ievadi skaitli!")

    return redirect('/')

#_____________________________________________________________________________________
# Dzēš ierakstus
@app.route('/dzest/<int:index>') 
def dzest(index):
    if index < len(dati):
        dati.pop(index) # Dzēš ierakstu no saraksta pēc indeksa
        saglabat() # Saglabā izmaiņas 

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