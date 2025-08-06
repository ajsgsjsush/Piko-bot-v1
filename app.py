
from flask import Flask, render_template, request, redirect, session
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret'

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        code = request.form['code']
        password = request.form.get('password')
        with open('codes.json', 'r') as f:
            codes = json.load(f)
        if code in codes:
            user = codes[code]
            if user['type'] == 'developer' and password != 'Lina_2006':
                return render_template('login.html', error='كلمة مرور خاطئة للمطور')
            if not user['device']:
                user['device'] = request.remote_addr
            elif user['device'] != request.remote_addr:
                return render_template('login.html', error='هذا الكود مستخدم على جهاز آخر')
            if datetime.strptime(user['expires_at'], '%Y-%m-%d %H:%M:%S') < datetime.now():
                return render_template('login.html', error='انتهت صلاحية الكود')
            session['type'] = user['type']
            session['code'] = code
            session['expires_at'] = user['expires_at']
            with open('codes.json', 'w') as f:
                json.dump(codes, f)
            return redirect('/dashboard')
        return render_template('login.html', error='كود غير صالح')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'type' not in session:
        return redirect('/')
    return render_template('dashboard.html', user_type=session['type'])

if __name__ == '__main__':
    app.run()
