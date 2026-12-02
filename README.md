# OUTR MCA website (Flask + MySQL)

1. `pip install -r requirements.txt`
2. Create the database: `mysql -u root -p < schema.sql`
3. Set environment variables (example):
   `export DB_USER=root DB_PASSWORD=yourpassword SECRET_KEY=some-long-random-string`
4. `python app.py` and open http://127.0.0.1:5000

Users (name, email, hashed password) are stored in the `users` table.
View them with: `SELECT id, name, email, created_at FROM users;`