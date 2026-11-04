
import pandas as pd  # type: ignore[reportMissingModuleSource]
from sklearn.linear_model import LogisticRegression# type: ignore[reportMissingModuleSource]
from sklearn.preprocessing import OneHotEncoder# type: ignore[reportMissingModuleSource]
from sklearn.model_selection import train_test_split# type: ignore[reportMissingModuleSource]
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report# type: ignore[reportMissingModuleSource]
from scipy.sparse import csr_matrix, hstack
from sklearn.preprocessing import StandardScaler
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import brier_score_loss
# data = pd.read_csv("ASSISTments.csv")
# data = data.drop(
#     columns=[
#         "MiddleSchoolId",
#         "MCAS",
#         "Enrolled",
#         "Selective",
#         "isSTEM",
#         "sumTime3SDWhen3RowRight",
#         "sumTimePerSkill",
#         "Prev5count",
#         "timeOver80",
#         "manywrong"
#     ]
# ) 
# data.to_csv("ClippedData1.csv")
# ORIGINAL dataset we used, Dropping columns we will not use for the program.

data = pd.read_csv("/home/rafane73/Downloads/Machine Learning/ASSISTments.csv")
data = data.sample(n=25000, random_state=42)
data["Ln-1"] = pd.to_numeric(data["Ln-1"])
#ln-1 is object of 'str' rather than int or float?
#changes to float64

# Commands with pandas 
# print(data.head()) #First five rows
# print(data.columns) #Column names
# print(data.shape) #Prints (rows,columns)
# print(data.info()) #Prints column name, data type, # of nonnull numbners
# print(data["correct"]) #Inspect a column
# print(data[["user_id","skill_id","correct"]])


# sample = data.head(1000)
# sample.to_csv("1000ass.csv", index=False)

later_usage = [
"studentId",
"problemId",
"assignmentId",
"InferredGender",
"SY ASSISTments Usage",
"totalFrSkillOpportunities",
"frTotalSkillOpportunitiesScaffolding",
"totalFrSkillOpportunitiesByScaffolding",
"timeGreater5Secprev2wrong"
]

rescaled_scores = [
"RES_BORED",
"RES_CONCENTRATING",
"RES_CONFUSED",
"RES_FRUSTRATED",
"RES_OFFTASK",
"RES_GAMING"
]
#we might not have this data before a student answers a question.



possible_leakage = [
"AveKnow",
"AveCarelessness",
"AveCorrect",
"NumActions",
"AveResBored",
"AveResEngcon",
"AveResConf",
"AveResFrust",
"AveResOfftask",
"AveResGaming",
"timeTaken",
"hint",
"hintCount",
"hintTotal",
"bottomHint",
"frIsHelpRequest",
"frTimeTakenOnScaffolding",
"frIsHelpRequestScaffolding",
"helpAccessUnder2Sec",
"timeGreater10SecAndNextActionRight",
"bottomHint"
]
#WIll this data take into account the entire set, or 
# just up to the record at the time?

historical_data = [
    "Ln-1",
    "frPast5WrongCount",
    "frPast8WrongCount",
    "past8BottomOut",
    "totalFrPercentPastWrong",
    "totalFrTimeOnSkill",
    "timeSinceSkill",
    "totalFrAttempted",
    "totalFrSkillOpportunities"
]

binary = [
    "original",
    "scaffold",
    "responseIsFillIn",
    "responseIsChosen",
    "endsWithScaffolding",
    "endsWithAutoScaffolding",
]

categories = [
    "skill",
    "problemType"
]

numeric_values = [
    "attemptCount",
    "past8BottomOut",
    "totalFrPercentPastWrong",
    "frPast5WrongCount",
    "frPast8WrongCount",
    "totalFrTimeOnSkill",
    "timeSinceSkill",
    "totalFrAttempted",
    "totalFrSkillOpportunities",
    "consecutiveErrorsInRow",
    "Ln-1"
]

feature_groups = (
    numeric_values + categories + binary)

required_columns = feature_groups + ["correct"]

X = data[feature_groups]
target = "correct"
y = data["correct"]
#next step: imports, logistic regression, etc

# learner = LogisticRegression()
# Creates the model, then learns the relationship
# between X and Y.

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.1,
    random_state=42 # allegedly makes the split repeatable.
)
# this will use most data to train, and then test with some data.
# We do this to ensure that the model actually learns instead
# of 'memorising' answers.
#it doesn't prevent memorising though.


X_train_categories = X_train[categories].fillna("missing")
X_test_categories = X_test[categories].fillna("missing")

encoder = OneHotEncoder(handle_unknown="ignore")
encoder.fit(X_train_categories)
X_train_categories_encoded = encoder.transform(X_train_categories)
X_test_categories_encoded = encoder.transform(X_test_categories)
# turns the categories into 0/1 numerics the model can understand.


numeric_binary = numeric_values + binary


X_train_numbi = X_train[numeric_binary].fillna(0)
X_test_numbi = X_test[numeric_binary].fillna(0)

scale = StandardScaler()
scale.fit(X_train_numbi)

X_train_numbi_scaled = scale.transform(X_train_numbi)
X_test_numbi_scaled = scale.transform(X_test_numbi)
X_train_numbi_s  = csr_matrix(X_train_numbi_scaled)
X_test_numbi_s = csr_matrix(X_test_numbi_scaled)


X_train_processed_scaled = hstack([
    X_train_numbi_s,
    X_train_categories_encoded
], format="csr")

X_test_processed_scaled = hstack([
    X_test_numbi_s,
    X_test_categories_encoded
], format="csr")

model = LogisticRegression(max_iter=1000)
model.fit(X_train_processed_scaled, y_train)
predictions = model.predict(X_test_processed_scaled)
probabilities = model.predict_proba(X_test_processed_scaled)
probability_correct = probabilities[:, 1]

# Confusion Matrix:
# [[1197  374]
#  [ 227  702]]
# Classification Report:
#               precision    recall  f1-score   support
#            0       0.84      0.76      0.80      1571
#            1       0.65      0.76      0.70       929
#     accuracy                           0.76      2500
#    macro avg       0.75      0.76      0.75      2500
# weighted avg       0.77      0.76      0.76      2500
# Getting roughly 76% accuracy.
#300+ highly confident guesses student will get answer wrong.
#however, only 1 guess was a wrong guess. 316 correct guesses.
#Brier: 0.1557
#No highly confident guesses (99%+) that student will get answer right
#Does have overconfidence however. of 60 guesses above 80%, 44 were correct
#Notes on this: 
#Use a sigmoid calibration method.
#cv is 5-fold training data, learn from predicitons that classifier didn't train on.
#ensemble uses cv predictions to train one cal, with a final classifier
#Calibration using a sigmoid or isotonic method does not change scores.
#mean is nearly the same, negigible difference.
#Regularisation via 5-fold Cross validation does not improve accuracy.

#AUDTING FEATURES
# %%
history = data.sort_values(
    ["studentId", "startTime"]
)
student = history["studentId"].iloc[0]
student_history = history[history["studentId"]==student]


columns = [
    "studentId",
    "problemId",
    "startTime",
    "skill",
    "correct",
    "attemptCount",
    "frPast5WrongCount",
    "Ln-1"
]

full_history = pd.read_csv(
    "/home/rafane73/Downloads/Machine Learning/ASSISTments.csv",
    usecols=columns
)

student_history = full_history[
    full_history["studentId"] == student
].sort_values("startTime")

print(student_history.head(30).to_string(index=False))