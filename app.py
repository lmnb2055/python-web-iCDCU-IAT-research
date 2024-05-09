import sqlite3
import json
from flask import Flask,session,request,redirect,url_for,render_template
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Dummy user data
users = {
    'admin': '1234',
    'wutz': '1234',
    'kuln': '1234'
}

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        if session!=None and session.get('username'):
            return redirect(url_for('index'))
        else:
            return render_template('login.html',pagename='login')
    elif request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html',pagename='login',error='Invalid username or password.')
    else:
        return render_template('login.html',pagename='login')

# Logout route
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

# Index route
@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html',pagename='home')

@app.route('/test')
def test():
    session['username'] = 'test' 
    return redirect(url_for('survey'))


@app.route('/index')
def index():
    if 'username' in session:
        return redirect(url_for('survey'))
    else:
        return redirect(url_for('login'))

@app.route('/survey', methods=['GET', 'POST'])
def survey():
    if request.method=='GET':
        if not session or not session.get('username'):
            return redirect(url_for('home'))
        else:
            conn = sqlite3.connect('./static/data/analysis.db')
            cur = conn.cursor()
            sql = 'SELECT question_id,question_type,question_desc FROM z_question ORDER BY question_order'
            cur.execute(sql)
            res = []
            for row in cur.fetchall():
                qId,qTp,qDesc = row
                res2 = []
                sql2 = 'SELECT option_id,option_desc FROM z_question_option WHERE question_id=%s ORDER BY option_order' % qId
                cur.execute(sql2)
                if qTp=='range':
                    tmp = cur.fetchone()
                    min,max,step = tmp[1].split(',')
                    min = int(min)
                    max = int(max)
                    step = int(step)
                    print(min,max,step)
                    #res2 = [min,max,step]
                    while min<max:
                        res2.append([min,"%s" % min])
                        min += step
                else:
                    for row2 in cur.fetchall():
                        oId,oDesc = row2
                        res2.append([oId,oDesc])
                res.append([qId,qTp,qDesc,res2])
            conn.close()
            username = session['username'] if session!=None and session.get('username') else 'test'
            return render_template('survey.html',pagename='survey',username=username,remoteAddr=request.remote_addr,res=res)
    else:
        username = session['username'] if session and session.get('username') else 'test'
        conn = sqlite3.connect('./static/data/analysis.db')
        cur = conn.cursor()
        for k in request.form.keys():
            sql = 'INSERT INTO survey_response (username,question_id,value,entered_date_time) VALUES (?,?,?,?)'
            cur.execute(sql,[username,k,request.form[k],datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        conn.commit()
        conn.close()
        return url_for('survey')

@app.route('/main/<int:iatID>', methods=['GET', 'POST'])
def main(iatID):
    if request.method=='GET':
        return render_template('main.html',pagename='main',iatID=iatID,result_data=[])

if __name__ == '__main__':
    app.run(debug=True)
    
