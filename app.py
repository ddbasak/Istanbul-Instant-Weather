import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import datetime 
import requests

load_dotenv()
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

#Veritabanı Modeli 
class Weather(db.Model):
    id = db.Column(db.Integer, primary_key=True) 
    sehir = db.Column(db.String(80), nullable=False) 
    tarih = db.Column(db.Date, nullable=False) 
    sicaklik = db.Column(db.Float, nullable=False) 
    aciklama = db.Column(db.String(120), nullable=False) 

    def __repr__(self):
        return f'<Hava Durumu: {self.sehir} - {self.tarih} - {self.sicaklik}°C>'

#API'den Veri Çekme
def get_weather_data(city):
    API_KEY = os.getenv('API_KEY')
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric&lang=tr"
    
    response = requests.get(url)

    if response.status_code != 200:
        return None
        
    data = response.json()

    weather_info = {
        "sehir": city.title(),
        "sicaklik": data['main']['temp'],
        "aciklama": data['weather'][0]['description'].title(),
        "tarih": datetime.date.today()
    }
    return weather_info

#Web Sayfası Rotaları
@app.route('/')
def index():
    weather_logs = Weather.query.order_by(Weather.tarih.desc()).all()
    return render_template('index.html', weather_logs=weather_logs)

@app.route('/add', methods=['POST'])
def add_city():
    city_name = request.form.get('city_name')
    
    if city_name:
        weather_data = get_weather_data(city_name)
        
        if weather_data:
            new_weather_entry = Weather(
                sehir=weather_data['sehir'],
                tarih=weather_data['tarih'],
                sicaklik=weather_data['sicaklik'],
                aciklama=weather_data['aciklama']
            )
            db.session.add(new_weather_entry)
            db.session.commit()
            
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(debug=True)