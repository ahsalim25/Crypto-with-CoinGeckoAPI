import joblib
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import mean_squared_error, accuracy_score
from sklearn.model_selection import train_test_split

from features import load_historical_data, engineer_features

# --- LOAD FEATURES ---
df_raw = load_historical_data()
df_feat = engineer_features(df_raw)

# --- MODEL: BTC Price Regression ---
X_btc_reg = df_feat[['TRUMP_return', 'TRUMP_volatility']]
y_btc_reg = df_feat['BTC_next_day']

X_train, X_test, y_train, y_test = train_test_split(X_btc_reg, y_btc_reg, test_size=0.2, shuffle=False)

model_btc = LinearRegression()
model_btc.fit(X_train, y_train)
y_pred = model_btc.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
print(f"📈 BTC Next-Day Price MSE: {mse:.4f}")
joblib.dump(model_btc, "btc_regressor.pkl")

# --- MODEL: ETH Price Regression ---
y_eth_reg = df_feat['ETH_next_day']
X_train, X_test, y_train, y_test = train_test_split(X_btc_reg, y_eth_reg, test_size=0.2, shuffle=False)

model_eth = LinearRegression()
model_eth.fit(X_train, y_train)
y_pred = model_eth.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
print(f"📈 ETH Next-Day Price MSE: {mse:.4f}")
joblib.dump(model_eth, "eth_regressor.pkl")

# --- MODEL: BTC Direction Classification ---
y_btc_class = df_feat['BTC_direction']
X_train, X_test, y_train, y_test = train_test_split(X_btc_reg, y_btc_class, test_size=0.2, shuffle=False)

clf_btc = RandomForestClassifier()
clf_btc.fit(X_train, y_train)
y_pred = clf_btc.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"🔍 BTC Direction Accuracy: {acc:.2%}")
joblib.dump(clf_btc, "btc_classifier.pkl")

# --- MODEL: ETH Direction Classification ---
y_eth_class = df_feat['ETH_direction']
X_train, X_test, y_train, y_test = train_test_split(X_btc_reg, y_eth_class, test_size=0.2, shuffle=False)

clf_eth = RandomForestClassifier()
clf_eth.fit(X_train, y_train)
y_pred = clf_eth.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"🔍 ETH Direction Accuracy: {acc:.2%}")
joblib.dump(clf_eth, "eth_classifier.pkl")

print("✅ All models trained and saved successfully.")
