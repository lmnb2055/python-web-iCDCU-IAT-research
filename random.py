import sqlite3
import random2
import datetime



### randomization plan, 1st catg, 2nd catg, total items to show
rounds = [
    [1, 2, 3],
    [3, 4, 3],
    #[3-1, 4-2, 3],
    #[3-1, 4-2, 3],
    #[2, 1, 3],
    #[3-2, 4-1, 3],
    #[3-2, 4-1, 3]
]

def main(iatID):
    print('Select IAT Test #%s, including:' % (iatID))
    ###
    conn = sqlite3.connect('/Users/riva5/OneDrive/文件/GitHub/202308_IAT-1/static/data/analysis.db')
    cur = conn.cursor()
    ###
    sql = 'SELECT * FROM z_test_catg WHERE iat_id=%s' % iatID
    cur.execute(sql)
    data = cur.fetchall()
    catgIDs = {}
    for row in data:
        print(row[1],row[2])
        catgIDs[row[1]] = row[2]

    
    ###
    conn_output = sqlite3.connect('/Users/riva5/OneDrive/文件/GitHub/202308_IAT-1/static/data/analysis.db')
    cur_output = conn_output.cursor()

    for i in range(0,len(rounds)):
        print("ROUND %s: " % (i+1))
        round = rounds[i]
        itemLimit = round[2]
        ###
        itemList = {}
        itemIDs = []
        for j in [0,1]:
            sql = "SELECT a.item_id,a.catg_id,a.item_type,a.item_desc FROM z_test_catg_item a WHERE 1=1 AND a.iat_id=%s AND a.catg_id=%s ORDER BY a.item_odr " % (iatID,round[j])
            cur.execute(sql)
            data = cur.fetchall()
            for row in data:
                itemList[row[0]] = row[1:]
                itemIDs.append(row[0])
        print(itemList)
        random2.shuffle(itemIDs)
        print(itemIDs)
        for itemID in itemIDs:
            #print(itemID,itemList[itemID])
            itemCatgID = itemList[itemID][0]
            itemDesc = itemList[itemID][2]
            print(itemDesc)
            startTime = datetime.datetime.now()
            answer = 'E' if itemCatgID==round[0] else 'I'
            userInput = ''
            while(userInput not in ['E','I']):
                userInput = input('Enter E (%s) I (%s): ' % (catgIDs[round[0]], catgIDs[round[1]]))
                userInput = userInput.upper()
            endTime = datetime.datetime.now()
            
            
            input_recorded = False  # Flag to track if input has been recorded for this trial
            while not input_recorded:
                time = endTime - startTime
                # Define the SQL query to insert values into the table
                sql_insert = '''INSERT INTO test_input (round_id, item_id, catg_id, item_desc, ans, correct, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)'''
                # transfer the boolean value to the text value to insert into sql database
                correct_value = '1' if userInput == answer else '0'
                # transfer the time format to insert the time into sql database
                time_stamp = str(time)
                # Extracting values for the SQL query
                values = (i+1, itemID, itemCatgID, itemDesc, answer, correct_value, time_stamp)
                # Execute the SQL query
                cur_output.execute(sql_insert, values)
                conn_output.commit()
                print((i+1),itemID,itemCatgID,itemDesc,answer,userInput==answer,time) # just print the first input time spent to see if the error latency for penalty needed

                input_recorded = True

            
                if userInput != answer:
                    total_time = datetime.datetime.now() - startTime  # Initialize total_time including error time
                    while userInput != answer:
                        print('Your answer is not correct! Please press the other key to continue.')
                        startTime = datetime.datetime.now()  # Update startTime for each iteration
                        userInput = input('Enter E (%s) I (%s): ' % (catgIDs[round[0]], catgIDs[round[1]]))
                        userInput = userInput.upper()
                        total_time += datetime.datetime.now() - startTime  # Accumulate the time spent incliding error time
                        print((i+1),itemID,itemCatgID,itemDesc,answer,userInput==answer,total_time) # just print the first input time spent to see if the error latency for penalty needed
            
    conn_output.close()
    ###
    conn.close()

if __name__ == "__main__":
    main(7)