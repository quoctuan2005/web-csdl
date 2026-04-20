from flask import Flask, render_template, request
import mysql.connector

app = Flask(_name_)

# Cấu hình kết nối cơ sở dữ liệu
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # Thay bằng username của bạn
        password="1234",  # Thay bằng password của bạn
        database="classicmodels"
    )

@app.route('/')
def index():
    return "Chào mừng bạn đến với hệ thống quản lý ClassicModels!"

# Chức năng tìm kiếm khách hàng
@app.route('/search_customer', methods=['GET', 'POST'])
def search_customer():
    customers = []
    if request.method == 'POST':
        search_term = request.form.get('search_term')
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Câu lệnh SQL tìm kiếm theo tên khách hàng
        query = "SELECT customerName, contactLastName, phone, city FROM customers WHERE customerName LIKE %s"
        cursor.execute(query, ('%' + search_term + '%',))
        
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
    
    return render_template('search.html', customers=customers)

if __name__ == '__main__':
    app.run(debug=True)