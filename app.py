from flask import Flask, render_template, request, redirect, session, url_for, flash
import pyodbc
import hashlib
from db import get_db_connection

app = Flask(__name__)
app.secret_key = 'your_secret_key'



# Hashing passwords
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Home page - Role selection
@app.route('/')
def home():
    return render_template('home.html')

# Login & Signup for both roles
@app.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        print(username,password)
        cursor.execute("SELECT * FROM userss WHERE username=? AND password=? AND role=?", username, password, role)
        user = cursor.fetchone()
        conn.close()
        if user:
            session['username'] = username
            session['role'] = role
            if role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('viewer_dashboard'))
        else:
            flash('Invalid credentials')
    return render_template('login.html', role=role)

@app.route('/signup/<role>', methods=['GET', 'POST'])
def signup(role):
    if request.method == 'POST':
        username = request.form['username']
        password =request.form['password']
        email=request.form['email']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO userss (username,email, password, role) VALUES (?,?, ?, ?)", username,email, password, role)
        conn.commit()
        conn.close()
        flash('Signup successful, please log in')
        return redirect(url_for('login', role=role))
    return render_template('signup.html', role=role)

@app.route('/logout')
def logout():
    role = session.get('role')
    session.clear()
    if role == 'admin':
        return redirect(url_for('login', role='viewer'))
    else:
        return redirect(url_for('login', role='admin'))

@app.route('/admin/dashboard')
def admin_dashboard():
    chart_labels = []
    chart_data = []

    try:
            conn=get_db_connection()
            cursor = conn.cursor()
            query = """
                SELECT c.name, SUM(f.amount) as total_funding
                FROM companies c
                JOIN funding_rounds f ON c.company_id = f.company_id
                GROUP BY c.name
                ORDER BY total_funding DESC
            """
            cursor.execute(query)
            rows = cursor.fetchall()

            chart_labels = [row[0] for row in rows]
            chart_data = [float(row[1]) for row in rows]

    except Exception as e:
        print("Error fetching chart data:", e)

    return render_template(
        'admin_dashboard.html',
        chart_labels=chart_labels,
        chart_data=chart_data
    )

@app.route('/admin/add_data', methods=['GET', 'POST'])
def add_data():
    conn = get_db_connection()
    cursor = conn.cursor()

         # Fetch countries
    cursor.execute("SELECT * FROM countries")
    countries = cursor.fetchall()
    # Fetch industries
    cursor.execute("SELECT * FROM industries")
    industries = cursor.fetchall()
    if request.method == 'POST':
        entity = request.form['entity']
        
        if entity == 'Company':
               name = request.form.get('name')  # Use .get() to avoid KeyError
               founded_year = request.form.get('year')
               valuation = request.form.get('valuation')
               industry_id = request.form.get('industry_id')
               country_id = request.form.get('country_id')
               if name and founded_year and industry_id and country_id:  # Check if all required fields are present
                   cursor.execute("INSERT INTO companies (company_name, founded_year, valuation, industry_id, country_id) VALUES (?, ?, ?, ?, ?)", 
                                  name, founded_year, valuation, industry_id, country_id)
                   conn.commit()
                   flash('Company added successfully')
               else:
                   flash('Please fill in all required fields for Company.')

        elif entity == 'Founder':
            name = request.form.get('name')
            gender = request.form.get('gender')
            country_id = request.form.get('country_id')

    # Check if all required fields are present
            if name and gender and country_id:  # Ensure all required fields are filled
                    cursor.execute("INSERT INTO founders (full_name, gender, country_id) VALUES (?, ?, ?)", 
                       name, gender, country_id)
                    conn.commit()
                    flash('Founder added successfully')
            else:
                    flash('Please fill in all required fields for Founder.')

        elif entity == 'Investor':
            name = request.form.get('name')
            investor_type = request.form.get('type')
            country_id = request.form.get('country_id')

    # Check if all required fields are present
            if name and investor_type and country_id:  # Ensure all required fields are filled
                cursor.execute("INSERT INTO investors (investor_name, type, country_id) VALUES (?, ?, ?)", 
                       name, investor_type, country_id)
                conn.commit()
                flash('Investor added successfully')
            else:
                flash('Please fill in all required fields for Investor.')

        elif  entity =='Link founder to company' :
            company_id=request.form.get('Company ID')
            founder_id=request.form.get('Founder id')

            if company_id and founder_id :
                 cursor.execute("insert into companyfounders (company_id,founder_id) values(?,?)",company_id,founder_id)
                 conn.commit()
                 flash('Founder and company Linked')
            else :
                 flash('Please Fill in both feilds')

        elif  entity =='Link Investor to company' :
            company_id=request.form.get('Company ID')
            investor_id=request.form.get('Investor id')
            investment_year=request.form.get('Investment Year')

            if company_id and investor_id and investment_year:
                 cursor.execute("insert into companyinvestors (company_id,investor_id,investment_year) values(?,?,?)",company_id,investor_id,investment_year)
                 conn.commit()
                 flash('Investor and company Linked')
            else :
                 flash('Please Fill in bothds')
        # Optionally, you can handle funding rounds here if needed

        conn.close()

    return render_template('add_data.html', entity=request.form.get('entity'),countri=countries,industri=industries)


    # Viewer Dashboard
@app.route('/viewer/dashboard', methods=['GET', 'POST'])
def viewer_dashboard():
    return render_template('viewer_dashboard.html')

@app.route('/viewer/search_company', methods=['GET'])
def search_company():
    results = []
    search_term = request.args.get('company_name')  # Get the company name from the query parameters

    if search_term:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                company_id AS id, 
                company_name AS company_name, 
                founded_year AS founded_year, 
                valuation AS valuation, 
                industry_id AS industry_id, 
                country_id AS country_id 
            FROM companies 
            WHERE LOWER(company_name) LIKE ?
        """, (f"%{search_term.lower()}%",))
        results = cursor.fetchall()
        conn.close()

    return render_template('search_company.html', results=results, search_term=search_term)

@app.route('/viewer/company_profile/<int:company_id>', methods=['GET'])
def company_profile(company_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch company details
    cursor.execute("SELECT * FROM companies WHERE company_id=?", (company_id,))
    company = cursor.fetchone()

    # Fetch founders associated with the company
    cursor.execute("SELECT f.* FROM founders f JOIN companyfounders c ON c.founder_id = f.founder_id WHERE c.company_id = ?; ", (company_id,))
    founders = cursor.fetchall()

    # Fetch investors associated with the company
    cursor.execute("SELECT i.* FROM investors i JOIN companyinvestors c ON c.investor_id = i.investor_id WHERE c.company_id = ?; ", (company_id,))
    investors = cursor.fetchall()

    # Fetch funding rounds associated with the company
    cursor.execute("SELECT * FROM fundingrounds WHERE company_id=? ORDER BY round_year", (company_id,))
    funding_rounds = cursor.fetchall()

    cursor.execute("SELECT * FROM industries WHERE industry_id=?", (company.industry_id,))
    industry = cursor.fetchone()

    conn.close()
    return render_template('company_profile.html',company=company,founders=founders,investors=investors,funding_rounds=funding_rounds,industry=industry)

@app.route('/viewer/founder_profile/<int:founder_id>', methods=['GET'])
def founder_profile(founder_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch company details
    cursor.execute("SELECT * FROM founders WHERE founder_id=?", (founder_id,))
    founder = cursor.fetchone()

    cursor.execute("select country_name from countries where country_id= ?; ",(founder.country_id))
    country=cursor.fetchone()

    # Fetch founders associated with the company
    cursor.execute("SELECT f.* FROM companies f JOIN companyfounders c ON c.company_id = f.company_id WHERE c.founder_id = ?; ", (founder_id,))
    companies = cursor.fetchall()


    conn.close()
    # Render the company profile template with the fetched data
    return render_template('founder_profile.html', companies=companies, founder=founder,country=country)

@app.route('/viewer/search_founder', methods=['GET'])
def search_founder():
    results = []
    search_term = request.args.get('founder_name')  # Get the company name from the query parameters

    if search_term:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                *
            FROM founders 
            WHERE LOWER(full_name) LIKE ?
        """, (f"%{search_term.lower()}%",))
        results = cursor.fetchall()
        conn.close()

    return render_template('search_founder.html', results=results, search_term=search_term)


@app.route('/viewer/investor_profile/<int:investor_id>', methods=['GET'])
def investor_profile(investor_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch company details
    cursor.execute("SELECT * FROM investors WHERE investor_id=?", (investor_id,))
    investor = cursor.fetchone()

    cursor.execute("select country_name from countries where country_id= ?; ",(investor.country_id))
    country=cursor.fetchone()

    # Fetch founders associated with the company
    cursor.execute("SELECT f.* FROM companies f JOIN companyinvestors c ON c.company_id = f.company_id WHERE c.investor_id = ?; ", (investor_id,))
    companies = cursor.fetchall()



    conn.close()
    # Render the company profile template with the fetched data
    return render_template('investor_profile.html', companies=companies, investor=investor,country=country)

@app.route('/viewer/search_investor', methods=['GET'])
def search_investor():
    results = []
    search_term = request.args.get('investor_name')  # Get the company name from the query parameters

    if search_term:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                *
            FROM investors 
            WHERE LOWER(investor_name) LIKE ?
        """, (f"%{search_term.lower()}%",))
        results = cursor.fetchall()
        conn.close()

    return render_template('search_investor.html', results=results, search_term=search_term)

@app.route('/viewer/search_industry', methods=['GET', 'POST'])
def search_industry():
    results = []
    search_term = request.args.get('industry_name')  # Get the company name from the query parameters

    if search_term:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                *
            FROM industries
            WHERE LOWER(industry_name) LIKE ?
        """, (f"%{search_term.lower()}%",))
        results = cursor.fetchall()
        conn.close()

    return render_template('search_industry.html', results=results, search_term=search_term)

@app.route('/viewer/industry_profile/<int:industry_id>', methods=['GET'])
def industry_profile(industry_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch company details
    cursor.execute("SELECT * FROM industries WHERE industry_id=?", (industry_id,))
    industry = cursor.fetchone()

    # Fetch founders associated with the company
    cursor.execute("SELECT f.* FROM companies f JOIN industries c ON c.industry_id = f.industry_id WHERE c.industry_id = ? order by valuation; ", (industry_id,))
    companies = cursor.fetchall()

    cursor.execute("SELECT f.* FROM companies f JOIN industries c ON c.industry_id = f.industry_id WHERE c.industry_id = ? order by valuation; ", (industry_id,))
    best_company = cursor.fetchone()

    
    cursor.execute("SELECT sum(f.valuation) FROM companies f JOIN industries c ON c.industry_id = f.industry_id WHERE c.industry_id = ? ; ", (industry_id,))
    valuation = cursor.fetchone()

    conn.close()
    # Render the company profile template with the fetched data
    return render_template('industry_profile.html', companies=companies, industry=industry,best_company=best_company,valuation=valuation) 

@app.template_filter('format_valuation')
def format_valuation(value):
    try:
        value = float(value)
        if value >= 1_000_000_000:
            return f"{value / 1_000_000_000:.2f}B"
        elif value >= 1_000_000:
            return f"{value / 1_000_000:.2f}M"
        else:
            return f"{value:,.0f}"
    except:
        return value


if __name__ == '__main__':
    app.run(debug=True)
