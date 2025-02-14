import sqlite3
import json
from flask import Flask,Response,session,request,redirect,url_for,render_template
from datetime import datetime
import random
import uuid

app = Flask(__name__)
app.secret_key = 'your_secret_key'

### {variable} = {terms in the paper}
### round = block
###
### 1: Office, 2: Home, 3: Male, 4: Female

### the order is based on the initial table
rounds_test = [
    ['3', '4', 3],
    ['1', '2', 3],
    ['1-3', '2-4', 3],
    ['1-3', '2-4', 3],
    ['4', '3', 3],
    ['1-4', '2-3', 3],
    ['1-4', '2-3', 3]
]

dbConn = './static/data/analysis.db'

# Login route
@app.route('/login', methods=['GET', 'POST'])
@app.route('/login/<lang_code>', methods=['GET', 'POST'])
def login(lang_code='EN'):
    if request.method == 'GET':
        if session!=None and session.get('username'):
            return redirect(url_for('index',lang_code=lang_code))
        else:
            return render_template('login.html',pagename='login',lang_code=lang_code,multilang=multilang(lang_code))
    elif request.method == 'POST':
        username = request.form['username'].upper()
        password = request.form['password']
        print('username,password:',username,username)
        users = get_users()
        print('get_users',users)
        if users!=None and username in users and users[username][0] == password:
            session['username'] = username
            print('this user info',username,users[username])
            lang_code = users[username][1]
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
    return redirect(url_for('home',lang_code=lang_code))

# Index route
@app.route('/')
@app.route('/home')
@app.route('/home/<lang_code>')
def home(lang_code='EN'):
    if 'lang_code' not in session:
        session['lang_code'] = lang_code
    return render_template('home.html',pagename='home',lang_code=lang_code,multilang=multilang(lang_code))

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
    if not session or not session.get('username'):
        return redirect(url_for('home',lang_code=lang_code))
    else:
        username = session['username']
        if request.method=='GET':
            ###
            conn = sqlite3.connect(dbConn)
            cur = conn.cursor()
            ###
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
            ###
            return render_template('survey.html',pagename='survey',lang_code=lang_code,multilang=multilang(lang_code),username=username,remoteAddr=request.remote_addr,res=res)
        ### POST
        else:
            ###
            conn = sqlite3.connect(dbConn)
            cur = conn.cursor()
            tms = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            test_id = uuid.uuid4()
            #print('test_id',test_id)
            session['test_id'] = test_id
            for k in request.form.keys():
                sql = f"INSERT INTO survey_response (user_id,test_id,question_id,question_value,entered_date_time) VALUES ('{username}','{test_id}','{k}','{request.form[k]}','{tms}')"
                print(sql)
                cur.execute(sql)
            conn.commit()
            conn.close()
            #return Response(f"<script>alert('your responses have been recorded! Next, you will take an implicit association test. ');window.location.href='/test/0/{lang_code}';</script>")
            return Response(f"<script>window.location.href='/test/0/{lang_code}';</script>")

@app.route('/test/<int:step>', methods=['GET', 'POST'])
@app.route('/test/<int:step>/<lang_code>', methods=['GET', 'POST'])
def test(step=0,lang_code='EN'):
    print('step',step)
    username = session.get('username') if session!=None and 'username' in session else 'anonymous'
    ### GET
    if request.method=='GET':    
        iatID = 1 if username=='test2' else 7
        print(username,iatID)
        iatDesc = 'Collaboration contre Rôle' if username=='test2' else 'Gender-Career'
        test_id = None
        if step==0:
            ###
            conn = sqlite3.connect(dbConn)
            cur = conn.cursor()
            sql = f'''
                SELECT a.catg_id,b.catg_desc,group_concat(item_desc),c.iat_id,c.iat_desc
                FROM z_test_catg_item a
                LEFT JOIN z_test_catg b
                ON a.iat_id=b.iat_id
                AND a.catg_id=b.catg_id
                LEFT JOIN z_test c
                ON a.iat_id=c.iat_id
                WHERE a.iat_id={iatID}
                GROUP BY a.catg_id,b.catg_desc
                ORDER BY a.catg_id
            '''
            #print(sql)
            data = cur.execute(sql)
            res = []
            for row in data:
                res.append([row[1],row[2]])
                if iatDesc==None:
                    iatDesc = row[-1]
            cur.close()
            conn.close()
            pagename = 'test_0'
        else:
            if step==1:
                test_id = uuid.uuid4()
                session['test_id'] = test_id
            else:
                test_id = session['test_id'] if session!=None and 'test_id' in session else uuid.uuid4()
            res = random_set(iatID,step)
            pagename = 'test_1'
        print(res)    
        return render_template('%s.html' % pagename,pagename=pagename,lang_code=lang_code,multilang=multilang(lang_code),username=username,remoteAddr=request.remote_addr,iat_id=iatID,iat_desc=iatDesc,test_id=test_id,step=step,round_tot=len(rounds_test),res=res)
    ### POST
    else:
        data = request.get_json()
        #print(data)
        time_start = datetime.strptime(data['time_start'],"%Y-%m-%d %H:%M:%S.%f")
        time_end = datetime.strptime(data['time_end'],"%Y-%m-%d %H:%M:%S.%f")
        time_dur = time_end-time_start
        #print(data['time_start'],data['time_end'],time_dur)
        ###
        conn = sqlite3.connect(dbConn)
        cur = conn.cursor()
        ###
        header = []
        vals = []
        for k in sorted(data.keys()):
            header.append(k)
            vals.append(str(data[k]).replace("'","''"))
        header += ['correct','user_id','time_dur']
        vals += ['Y' if data['keystroke']==data['answer'] else 'N',username,str(time_dur)[:-3]]
        sql = f"INSERT INTO test_input ({','.join(header)}) VALUES ('" + "','".join(vals) + "')"
        #print(sql)
        cur.execute(sql)
        ###
        cur.close()
        conn.commit()
        conn.close()
        return json.dumps({})
    
@app.route('/test/report/<test_id>', methods=['GET'])
@app.route('/test/report/<test_id>/<lang_code>', methods=['GET'])
def test_report(test_id=None,lang_code='EN'):
    if test_id!=None:
        ###
        conn = sqlite3.connect(dbConn)
        cur = conn.cursor()
        ###
        sql = f"SELECT * FROM test_input WHERE 1=1 AND test_id='{test_id}' ORDER BY time_start "
        cur.execute(sql)
        rows = cur.fetchall()
        col_nms = [desc[0] for desc in cur.description]
        res = [dict(zip(col_nms, row)) for row in rows]
        #print(res)
        iat_id = res[0]['iat_id']
        iat_desc = res[0]['iat_desc']
        ###
        cur.close()
        conn.commit()
        conn.close()
        return render_template('test_report.html',pagename='test_report',lang_code=lang_code,multilang=multilang(lang_code),test_id=test_id,iat_id=iat_id,iat_desc=iat_desc,res=res)

####################
### functions
####################
def get_users():
    ###
    conn = sqlite3.connect(dbConn)
    cur = conn.cursor()
    ###
    sql = 'SELECT * FROM user '
    cur.execute(sql)
    data = cur.fetchall()
    ###
    res = {}
    for row in data:
        res[row[0]] = row[1:]
    ###
    cur.close()
    conn.close()
    ###
    return res 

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
    print(i)
    ###
    conn = sqlite3.connect(dbConn)
    cur = conn.cursor()
    ###
    round = rounds_test[i]
    #print('round',round)
    ###
    sql = f"SELECT catg_id,catg_desc FROM z_test_catg WHERE iat_id={iatID}"
    cur.execute(sql)
    data = cur.fetchall()
    iatCatgMap = {}
    for row in data:
        iatCatgMap[str(row[0])] = row[1]
    #print(iatCatgMap)
    ###
    itemList = {}
    itemOdr = []
    for j in [0,1]:
        sql = f"SELECT a.item_id,a.catg_id,a.item_type,a.item_desc FROM z_test_catg_item a WHERE 1=1 AND a.iat_id={iatID} "
        if '-' in round[j]:
            sql += f"AND a.catg_id IN ({','.join(round[j].split('-'))}) "
        else:
            sql += f"AND a.catg_id={round[j]} "
        sql += "ORDER BY a.item_odr "
        #print(sql)
        cur.execute(sql)
        data = cur.fetchall()
        for row in data:
            itemList[row[0]] = [str(row[1]),row[2],row[3]]
            itemOdr.append(row[0])
    #print('itemList',itemList)
    random.shuffle(itemOdr)
    #print('itemOdr',itemOdr)
    res = {}
    res['round'] = round
    res['round_desc'] = []
    for j in [0,1]:
        if '-' in round[j]:
            [ja,jb] = round[j].split('-')
            res['round_desc'].append(f"{iatCatgMap[ja]}-{iatCatgMap[jb]}")
        else:
            res['round_desc'].append(iatCatgMap[round[j]])
    res['item_list'] = itemList
    res['item_odr'] = itemOdr[0:round[-1]]
    #res['view_type'] = '1' if '-' not in round[0] and '-' not in round[1] else '2'
    print(json.dumps(res))
    return res

if __name__ == '__main__':
    app.run(debug=True)
    
