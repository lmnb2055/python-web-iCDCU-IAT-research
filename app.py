import sqlite3
import json
from flask import Flask,request,render_template

app = Flask(__name__)

@app.route("/")
def hello_world():
    return "<p>Hello, World!!!!</p>"

@app.route('/survey')
def survey():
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
            min,max,inc = tmp[1].split(',')
            min = int(min)
            max = int(max)
            inc = int(inc)
            print(min,max,inc)
            while min<max:
                res2.append([min,"Year %s" % min])
                min += inc
        else:
            for row2 in cur.fetchall():
                oId,oDesc = row2
                res2.append([oId,oDesc])
        res.append([qId,qTp,qDesc,res2])
    conn.close()
    return json.dumps(res,indent=1)

@app.route('/main/<int:iatID>', methods=['GET', 'POST'])
def main(iatID):
    if request.method=='GET':
        return render_template('main.html',pagename='main',iatID=iatID,result_data=[])

if __name__ == '__main__':
    app.run(debug=True)
    
