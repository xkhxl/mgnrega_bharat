from flask import Flask, jsonify, request, render_template
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('mgnrega.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/districts')
def districts():
    conn = get_db_connection()
    districts = conn.execute(
        'SELECT DISTINCT district_name FROM mgnrega_data ORDER BY district_name ASC'
    ).fetchall()
    conn.close()
    return jsonify([d['district_name'] for d in districts])

@app.route('/performance')
def performance():
    district = request.args.get('district')
    if not district:
        return jsonify({'error': 'District parameter missing'}), 400

    conn = get_db_connection()
    rows = conn.execute(
        '''
        SELECT 
            district_name,
            fin_year,
            Total_Households_Worked,
            Total_Exp,
            Average_days_of_employment_provided_per_Household
        FROM mgnrega_data
        WHERE district_name = ?
        ORDER BY fin_year ASC
        ''', 
        (district,)
    ).fetchall()
    conn.close()

    if not rows:
        return jsonify({'error': 'District not found'}), 404

    data = [
        {
            'year': r['fin_year'],
            'households_worked': r['Total_Households_Worked'],
            'expenditure': r['Total_Exp'],
            'avg_days': r['Average_days_of_employment_provided_per_Household']
        }
        for r in rows
    ]

    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)