import sqlite3
import sys
from pathlib import Path

dbpath = Path("~/Downloads/Machine Learning/Selacurity Studies/questionbase.db").expanduser().resolve()
#this line so gat damn LONGGG i dont know h ow to shorten it without 
#createing more errors


#Retrieves the session ID as a CLI argument
#Allows python to receive argyuments when its launched 
#from the terminal
session_id = sys.argv[1]

connection = sqlite3.connect(
    f"{dbpath.as_uri()}?mode=ro"
) #read only mode

connection.row_factory = sqlite3.Row

cursor = connection.cursor()

cursor.execute("""
               SELECT
               sr.responseId,
               sr.questionId,
               q.topic,
               sr.isCorrect,
               sr.answeredAt
               FROM student_responses AS sr
               JOIN questions AS q
               ON sr.questionId = q.questionId
               WHERE sr.sessionId = ?
               ORDER BY sr.responseId ASC
               """, (session_id,))

history = cursor.fetchall()
# END OF  THE FETCHING PART OF USER HISTORY
# line break

from collections import defaultdict

performance = defaultdict(lambda: {"correct": 0, "attempts": 0})

for response in history:
    domain = response["topic"]
    
    performance[domain]["attempts"] += 1
    performance[domain]["correct"] += response["isCorrect"]
    
for domain, stats in performance.items():
    accuracy = stats["correct"] / stats["attempts"]
    print(f"{domain}: {accuracy:.2%}")
    
connection.close()