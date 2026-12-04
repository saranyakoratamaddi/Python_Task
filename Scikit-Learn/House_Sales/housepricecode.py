# Importing required libraries
import numpy as np                  # For numerical operations
import pandas as pd                 # For handling datasets

# Loading dataset
dataset = pd.read_csv("kc_house_data.csv")   # Read CSV file
print(dataset.head())                        # Display first 5 rows

# Remove rows having missing values
dataset = dataset.dropna()

# Selecting features (X) and target (y)
# Target = price (a number), so this is a REGRESSION problem
X = dataset[['bedrooms','bathrooms','sqft_living','sqft_lot','floors','waterfront',
             'view','condition','grade','sqft_above','sqft_basement','yr_built',
             'lat','long']].values
y = dataset['price'].values

# Display shape of data
print('-'*80)
print(f'Shape of X is {X.shape}\nShape of y is {y.shape}')

# Splitting dataset into training (80%) and testing (20%) sets
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0
)

print('-'*80)
print(f"Length of X_train: {len(X_train)}\nLength of X_test: {len(X_test)}")
print(f"Length of y_train: {len(y_train)}\nLength of y_test: {len(y_test)}")


# -----------------------------
# Feature Scaling
# -----------------------------
# Features have different ranges (bedrooms = 1-10, sqft_lot = thousands).
# Large values dominate small values, so we scale all features.
# Formula: Z = (X - Mean) / Standard Deviation  -> Mean = 0, Std = 1
from sklearn.preprocessing import StandardScaler
sc = StandardScaler()

# fit() learns mean & std from training data, transform() applies the scaling
X_train = sc.fit_transform(X_train)

# For test data use only transform (do NOT fit again)
X_test = sc.transform(X_test)

# Price is also scaled (needed mainly for SVR; other models are not affected)
sc_y = StandardScaler()
y_train = sc_y.fit_transform(y_train.reshape(-1, 1)).ravel()
y_test = sc_y.transform(y_test.reshape(-1, 1)).ravel()


# -----------------------------
# Evaluation Metric
# -----------------------------
# Accuracy is used for classification. For regression we use the R2 score.
# R2 score shows how well the model explains the price:
#   1 (100%) = perfect prediction, 0 = very poor
from sklearn.metrics import r2_score


# ============================================================
# 1. Support Vector Regression (SVR)
# ============================================================
# SVR is the regression version of SVM.
# It fits a line/curve that keeps most points within a small error margin.

from sklearn.svm import SVR
classifier = SVR()
print(classifier)

# Train model
classifier.fit(X_train, y_train)

# Predict test data
y_pred = classifier.predict(X_test)

# Evaluate
print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 2. Linear Regression
# ============================================================
# Fits a straight line: price = w1*x1 + w2*x2 + ... + b
# Works well when the relationship between inputs and price is linear.

from sklearn.linear_model import LinearRegression
classifier = LinearRegression()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 3. K-Nearest Neighbors (KNN) Regressor
# ============================================================
# Predicts the price of a house as the average price of its K most similar houses.
# (Naive Bayes is only for classification, so KNN is used instead.)

from sklearn.neighbors import KNeighborsRegressor
classifier = KNeighborsRegressor()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 4. Decision Tree Regressor
# ============================================================
# Splits data into branches based on feature values (like a flowchart).
# Each final leaf gives the average price of the houses in it.

from sklearn.tree import DecisionTreeRegressor
classifier = DecisionTreeRegressor()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 5. Random Forest Regressor
# ============================================================
# Builds many decision trees and takes the average of their predictions.
# It gives better accuracy and reduces overfitting.

from sklearn.ensemble import RandomForestRegressor
classifier = RandomForestRegressor()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 6. Gradient Boosting Regressor   (extra algorithm)
# ============================================================
# Builds trees one after another.
# Each new tree tries to correct the mistakes of the previous trees.
# Usually gives very good results on tabular data like house prices.

from sklearn.ensemble import GradientBoostingRegressor
classifier = GradientBoostingRegressor()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 7. Polynomial Regression   (extra algorithm)
# ============================================================
# Linear Regression applied on squared / combined features (curved relationship).
# House price does not always increase in a straight line with size, so curves help.

from sklearn.preprocessing import PolynomialFeatures
poly = PolynomialFeatures(degree=2)          # Creates x^2 and x1*x2 terms
X_train_poly = poly.fit_transform(X_train)
X_test_poly = poly.transform(X_test)

classifier = LinearRegression()
print(classifier)

classifier.fit(X_train_poly, y_train)
y_pred = classifier.predict(X_test_poly)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
