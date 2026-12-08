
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

data = pd.read_csv("/home/rafane73/Downloads/Machine Learning/ASSISTments_synthetic.csv")
data = data.sample(n=25000, random_state=42)
data["Ln-1"] = pd.to_numeric(data["Ln-1"])
#ln-1 is object of 'str' rather than int or float?
#changes to float64
data = data.sort_values(
    ["startTime", "action_num"]
)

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

# binary = [
#     "original",
#     "scaffold",
#     "responseIsFillIn",
#     "responseIsChosen"
# ]

categories = [
    "skill"
]

numeric_values = [
    "totalFrPercentPastWrong",
    "frPast5WrongCount",
    "frPast8WrongCount",
    "timeSinceSkill",
    "totalFrAttempted",
    "totalFrSkillOpportunities"
]

# possibly_future_features = [
#     "endsWithScaffolding",
#     "endsWithAutoScaffolding",
#     "attemptCount",
#     "consecutiveErrorsInRow"
# 
# ]
#Version 1 was trained with these features.
#Version 2 will be trained without them.
# Originally Ln-1 was on this list, but it appears safe.
#consectuiveErrorsInRow improves acc, but indicates leakage.

feature_groups = (
    numeric_values + categories)

required_columns = feature_groups + ["correct"]

X = data[feature_groups]
target = "correct"
y = data["correct"]
#next step: imports, logistic regression, etc

# learner = LogisticRegression()
# Creates the model, then learns the relationship
# between X and Y.
cutoff = data["startTime"].quantile(0.80)
train_data = data[data["startTime"] < cutoff].copy()
test_data = data[data["startTime"]>= cutoff].copy()

X_train = train_data[feature_groups]
y_train = train_data["correct"]
X_test = test_data[feature_groups]
y_test = test_data["correct"]


X_train_categories = X_train[categories].fillna("missing")
X_test_categories = X_test[categories].fillna("missing")

encoder = OneHotEncoder(handle_unknown="ignore")
encoder.fit(X_train_categories)
X_train_categories_encoded = encoder.transform(X_train_categories)
X_test_categories_encoded = encoder.transform(X_test_categories)
# turns the categories into 0/1 numerics the model can understand.


# numeric_binary = numeric_values + binary
#replaced all instances of numeric bninary with numeric,
# Because i dont need any of thebinary values.

X_train_numbi = X_train[numeric_values].fillna(0)
X_test_numbi = X_test[numeric_values].fillna(0)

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
accuracy = accuracy_score(y_test, predictions)
brier = brier_score_loss(y_test, probability_correct)

import joblib

model_bundle = {
    "model": model,
    "scaler": scale,
    "encoder": encoder,
    "numeric_columns": numeric_values,
    "categorical_columns": categories
}

joblib.dump(model_bundle, "Sec_model_bundle.joblib")

# print("Acc: ", accuracy)
# print("Brier: ", brier)
# cm = confusion_matrix(y_test, predictions)

# print("Confusion Matrix:")
# print(cm)


# print("Model classes:", model.classes_)

# print("Minimum probability:", probability_correct.min())
# print("Maximum probability:", probability_correct.max())
# print("Mean probability:", probability_correct.mean())

# print("Probability percentiles:")
# print(np.percentile(
#     probability_correct,
#     [0, 10, 25, 50, 75, 90, 100]
# ))

# print("Predictions >= 0.5:",
#       np.sum(probability_correct >= 0.5))


# from sklearn.metrics import roc_auc_score, average_precision_score
# from sklearn.metrics import brier_score_loss
# import numpy as np

# print("Training correctness rate:", y_train.mean())
# print("Testing correctness rate:", y_test.mean())

# print("ROC-AUC:",
#       roc_auc_score(y_test, probability_correct))

# print("Average Precision:",
#       average_precision_score(y_test, probability_correct))

# baseline_probability = y_train.mean()

# baseline_brier = brier_score_loss(
#     y_test,
#     np.full(len(y_test), baseline_probability)
# )

# print("Baseline Brier:", baseline_brier)
# print("Model Brier:", brier)


# Training correctness rate: 0.3624
# Testing correctness rate: 0.403
# ROC-AUC: 0.5062721381930331
# Average Precision: 0.3994095996343594
# Baseline Brier: 0.24223935999999993
# Model Brier: 0.24263873744472425
# Model classes: [0 1]
# Minimum probability: 0.281557714580163
# Maximum probability: 0.4946086619165869
# Mean probability: 0.36791589496713334
# Probability percentiles:
# [0.28155771 0.31923941 0.3440145  0.36694159 0.39411545 0.40971849
#  0.49460866]
# Predictions >= 0.5: 0
# Acc:  0.597
# Brier:  0.24263873744472425
# Confusion Matrix:
# [[2985    0]
#  [2015    0]]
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