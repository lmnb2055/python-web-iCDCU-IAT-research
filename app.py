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
@app.route('/login/<long_code>', methods=['GET', 'POST'])
def login(lang_code='EN'):
    if request.method == 'GET':
        if session!=None and session.get('username'):
            return redirect(url_for('index/%s' % lang_code))
        else:
            return render_template('login.html',pagename='login',multilang=multilang(lang_code))
    elif request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('index',lang_code=lang_code))
        else:
            return render_template('login.html',pagename='login',multilang=multilang(lang_code),error='Invalid username or password.')
    else:
        return render_template('login.html',pagename='login',multilang=multilang(lang_code))

# Logout route
@app.route('/logout')
@app.route('/logout/<lang_code>')
def logout(lang_code='EN'):
    session.pop('username', None)
    return redirect(url_for('index',lang_code=lang_code))

# Index route
@app.route('/')
@app.route('/home')
@app.route('/home/<lang_code>')
def home(lang_code='EN'):
    if 'lang_code' not in session:
        session['lang_code'] = lang_code
    return render_template('home.html',pagename='home',multilang=multilang(lang_code))

@app.route('/test')
@app.route('/test/<lang_code>')
def test(lang_code='EN'):
    session['username'] = 'test' 
    return redirect(url_for('survey',lang_code=lang_code))


@app.route('/index')
@app.route('/index/<lang_code>')
def index(lang_code='EN'):
    if 'username' in session:
        return redirect(url_for('survey',lang_code=lang_code))
    else:
        return redirect(url_for('login',lang_code=lang_code))

@app.route('/survey', methods=['GET', 'POST'])
@app.route('/survey/<lang_code>',methods=['GET', 'POST'])
def survey(lang_code='EN'):
    if request.method=='GET':
        if not session or not session.get('username'):
            return redirect(url_for('home',lang_code=lang_code))
        else:
            conn = sqlite3.connect(dbConn)
            cur = conn.cursor()
            sql = f'SELECT question_id,question_type,question_desc_{lang_code} FROM z_survey_question ORDER BY question_order '
            cur.execute(sql)
            res = []
            for row in cur.fetchall():
                qId,qTp,qDesc = row
                res2 = []
                sql2 = f'SELECT option_id,option_desc_{lang_code} FROM z_survey_question_option WHERE question_id={qId} ORDER BY option_order '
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
            return render_template('survey.html',pagename='survey',multilang=multilang(lang_code),username=username,remoteAddr=request.remote_addr,res=res)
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
@app.route('/training/<lang_code>/<step>', methods=['GET', 'POST'])
def training(step=0,lang_code='EN'):
    step = int(step)
    if request.method=='GET':
        iatID = 1
        iatDesc = 'Collaboration versus Role'
        print('step',step)
        if step==0:
            conn = sqlite3.connect(dbConn)
            cur = conn.cursor()
            sql = f'''
                SELECT a.catg_id,b.catg_desc,group_concat(item_desc)
                FROM z_test_catg_item a
                LEFT JOIN z_test_catg b
                ON a.iat_id=b.iat_id
                AND a.catg_id=b.catg_id
                WHERE a.iat_id={iatID}
                GROUP BY a.catg_id,b.catg_desc
                ORDER BY a.catg_id
            '''
            data = cur.execute(sql)
            res = []
            for row in data:
                res.append([row[1],row[2]])
            conn.close()
        else:
            res = random_set(iatID,step)
        print(res)
        return render_template('training_%s.html' % step,pagename='training',multilang=multilang(lang_code),iat_id=iatID,iat_desc=iatDesc,step=step,res=res)

### remove this?
@app.route('/main/<int:iatID>', methods=['GET', 'POST'])
def main(iatID):
    if request.method=='GET':
        return render_template('main.html',pagename='main',iatID=iatID,result_data=[])

####################
### functions
####################
def multilang(langCode):
    if langCode==None or langCode=='':
        langCode = 'EN'
    conn = sqlite3.connect(dbConn) 
    cur = conn.cursor()
    ###
    sql = "SELECT name FROM pragma_table_info('multilang') WHERE 1=1 "
    cur.execute(sql)
    varList = []
    for row in cur.fetchall():
        varList.append(row[0])
    #print(varList)
    ###
    sql = "SELECT %s FROM multilang WHERE lang_code='%s'" % (','.join(varList),langCode)
    cur.execute(sql)
    res = {}
    j = 0
    for col in cur.fetchone():
        #print(varList[j],col)
        res[varList[j]] = col
        j+=1
    ###
    conn.close()
    return res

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
    
