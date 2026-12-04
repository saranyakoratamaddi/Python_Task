# Importing required libraries
import numpy as np
import pandas as pd

# Loading dataset
dataset = pd.read_csv("cardata.csv")
print(dataset.head())

# Remove rows having missing values
dataset = dataset.dropna()

# Selecting features (X) and target (y)
# Target = Selling_Price, so this is a REGRESSION problem.
# Car_Name is not used because it is an identifier with many different values.
X = dataset[['Year', 'Present_Price', 'Kms_Driven', 'Fuel_Type',
             'Seller_Type', 'Transmission', 'Owner']]
y = dataset['Selling_Price'].values

# Convert categorical columns into numeric columns.
# Machine learning algorithms work with numbers, not text categories.
X = pd.get_dummies(X, columns=['Fuel_Type', 'Seller_Type', 'Transmission'],
                   drop_first=True, dtype=int).values

# Display shape of data
print('-' * 80)
print(f'Shape of X is {X.shape}\nShape of y is {y.shape}')

# Splitting dataset into training (80%) and testing (20%) sets
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0
)

print('-' * 80)
print(f"Length of X_train: {len(X_train)}\nLength of X_test: {len(X_test)}")
print(f"Length of y_train: {len(y_train)}\nLength of y_test: {len(y_test)}")

# -----------------------------
# Feature Scaling
# -----------------------------
# Features have different ranges, so we scale them.
from sklearn.preprocessing import StandardScaler
sc = StandardScaler()
X_train = sc.fit_transform(X_train)
X_test = sc.transform(X_test)

# Scale the target values. R2 is unchanged by this scaling.
sc_y = StandardScaler()
y_train = sc_y.fit_transform(y_train.reshape(-1, 1)).ravel()
y_test = sc_y.transform(y_test.reshape(-1, 1)).ravel()

# Evaluation Metric
# Accuracy is used for classification. For regression we use the R2 score.
from sklearn.metrics import r2_score


# ============================================================
# 1. Support Vector Regression (SVR)
# ============================================================
from sklearn.svm import SVR
classifier = SVR()
print(classifier)
classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 2. Linear Regression
# ============================================================
from sklearn.linear_model import LinearRegression
classifier = LinearRegression()
print(classifier)
classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 3. K-Nearest Neighbors (KNN) Regressor
# ============================================================
from sklearn.neighbors import KNeighborsRegressor
classifier = KNeighborsRegressor()
print(classifier)
classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 4. Decision Tree Regressor
# ============================================================
from sklearn.tree import DecisionTreeRegressor
classifier = DecisionTreeRegressor(random_state=0)
print(classifier)
classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 5. Random Forest Regressor
# ============================================================
from sklearn.ensemble import RandomForestRegressor
classifier = RandomForestRegressor(random_state=0)
print(classifier)
classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 6. Gradient Boosting Regressor
# ============================================================
from sklearn.ensemble import GradientBoostingRegressor
classifier = GradientBoostingRegressor(random_state=0)
print(classifier)
classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))


# ============================================================
# 7. Polynomial Regression
# ============================================================
from sklearn.preprocessing import PolynomialFeatures
poly = PolynomialFeatures(degree=2)
X_train_poly = poly.fit_transform(X_train)
X_test_poly = poly.transform(X_test)

classifier = LinearRegression()
print(classifier)
classifier.fit(X_train_poly, y_train)
y_pred = classifier.predict(X_test_poly)
print('\\n' + '-' * 20 + ' R2 Score on the Test set ' + '-' * 20)
print("{:.2%}".format(r2_score(y_test, y_pred)))
