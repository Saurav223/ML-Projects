from flask import Flask, render_template, request
import pickle
import pandas as pd
import numpy as np

app = Flask(__name__)
model = pickle.load(open('LinearRegressionModel.pkl', 'rb'))
car = pd.read_csv('Cleaned_Car_data.csv')


@app.route('/', methods=['GET', 'POST'])
def index():
    companies = sorted(car['company'].unique())
    car_models = sorted(car['name'].unique())
    years = sorted(car['year'].unique(), reverse=True)
    fuel_type = sorted(car['fuel_type'].unique())

    companies.insert(0, 'Select Company')

    prediction_text = None

    if request.method == 'POST':
        company = request.form.get('company')
        car_model = request.form.get('car_model')
        year = int(request.form.get('year'))
        fuel = request.form.get('fuel_type')
        driven = int(request.form.get('kilo_driven'))

        input_df = pd.DataFrame(
            [[car_model, company, year, driven, fuel]],
            columns=['name', 'company', 'year', 'kms_driven', 'fuel_type']
        )

        pred_inr = model.predict(input_df)[0]
        pred_npr = pred_inr * 1.6  # Convert INR to NPR (1 INR = 1.60 NPR)
        prediction_text = f"NPR {np.round(pred_npr, 2):,}"

    return render_template(
        'index.html',
        companies=companies,
        car_models=car_models,
        years=years,
        fuel_type=fuel_type,
        prediction=prediction_text
    )


if __name__ == '__main__':
    app.run(debug=True)