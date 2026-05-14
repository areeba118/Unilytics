Unilytics: Data Intelligence Platform for Unicorn Startups
Unilytics is a comprehensive analytics and intelligence dashboard designed to aggregate, visualize, and query structured data on global unicorn startups. The platform includes a custom ETL (Extract, Transform, Load) pipeline to scrape financial data, normalize it, and serve it through a role-based, interactive web interface.

🚀 Key Features
Custom ETL Pipeline: Automated data ingestion scripts using Pandas and BeautifulSoup to scrape unicorn startup data from Wikipedia and other research sources.

Role-Based Access Control (RBAC): Secure authentication system with distinct views for Administrators (data management) and Viewers (data discovery).

Dynamic Data Visualization: Real-time funding charts using Chart.js, providing visual insights into market valuations and funding trends.

Advanced Query Engine: Search functionality enabling complex lookups across Companies, Founders, Investors, and Industries.

Relational Database Architecture: Optimized SQL Server schema to handle complex relationships between founders, companies, and investment rounds.

🛠️ Technical Stack
Backend: Python, Flask (Web Framework)

Database: MS SQL Server (via pyodbc)

Data Processing: Pandas, BeautifulSoup4

Frontend: HTML5, CSS3, JavaScript (Chart.js for visualizations)

Environment: Ubuntu (WSL) / Windows

📂 Project Architecture
The platform operates on a modular architecture:

Data Layer: Data_extractor.py and investor_scrapper.py fetch raw data.

Transformation Layer: Data_insertor.py and investor_insertor.py clean, map, and load data into the SQL database.

Application Layer: app.py serves as the core Flask controller, handling routing, session management, and business logic.

Presentation Layer: Jinja2 templates and CSS provide a responsive dashboard and profile-view interface.
