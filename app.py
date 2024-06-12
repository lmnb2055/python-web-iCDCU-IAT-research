import sqlite3
import json
from flask import Flask,Response,session,request,redirect,url_for,render_template
from datetime import datetime
import random

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Dummy user data
users = {
    'admin': '1234',
    'wutz': '1234',
    'kuln': '1234'
}

dbConn = './static/data/analysis.db'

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
            conn = sqlite3.connect(dbConn)
            cur = conn.cursor()
            sql = 'SELECT question_id,question_type,question_desc FROM z_survey_question ORDER BY question_order'
            cur.execute(sql)
            res = []
            for row in cur.fetchall():
                qId,qTp,qDesc = row
                res2 = []
                sql2 = 'SELECT option_id,option_desc FROM z_survey_question_option WHERE question_id=%s ORDER BY option_order' % qId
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
        conn = sqlite3.connect(dbConn)
        cur = conn.cursor()
        for k in request.form.keys():
            sql = 'INSERT INTO survey_response (u_id,q_id,q_value,entered_date_time) VALUES (?,?,?,?)'
            cur.execute(sql,[username,k,request.form[k],datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        conn.commit()
        conn.close()
        return Response("<script>alert('your responses have been recorded! Next, you will take a mock implicit association test. ');window.location.href='/training/0';</script>")
    
@app.route('/training/<step>', methods=['GET', 'POST'])
def training(step=0):
    if request.method=='GET':
        iatID = 7
        res = random_set(iatID,step)
        return render_template('training_%s.html' % step,pagename='training',iatID=iatID,step=step,res=res)

@app.route('/main/<int:iatID>', methods=['GET', 'POST'])
def main(iatID):
    if request.method=='GET':
        return render_template('main.html',pagename='main',iatID=iatID,result_data=[])

def random_set(iatID,step):
    ### randomization plan, 1st catg, 2nd catg, total items to show
    i = int(step)-1
    rounds = [
        [1, 2, 3],
        [3, 4, 3],
        #[3-1, 4-2, 3],
        #[3-1, 4-2, 3],
        #[2, 1, 3],
        #[3-2, 4-1, 3],
        #[3-2, 4-1, 3]
    ]
    ###
    conn = sqlite3.connect(dbConn)
    cur = conn.cursor()
    ###
    round = rounds[i]
    print(round)
    ###
    itemList = {}
    itemOdr = []
    for j in [0,1]:
        sql = "SELECT a.item_id,a.catg_id,a.item_type,a.item_desc FROM z_test_catg_item a WHERE 1=1 AND a.iat_id=%s AND a.catg_id=%s ORDER BY a.item_odr " % (iatID,round[j])
        cur.execute(sql)
        data = cur.fetchall()
        for row in data:
            itemList[row[0]] = row[1:]
            itemOdr.append(row[0])
    print(itemList)
    random.shuffle(itemOdr)
    print(itemOdr)
    res = {}
    res['round'] = round
    res['item_list'] = itemList
    res['item_odr'] = itemOdr
    #print(json.dumps(res))
    #return json.dumps(res)
    return res

if __name__ == '__main__':
    app.run(debug=True)
    
