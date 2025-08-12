import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder
from imblearn.over_sampling import SMOTE
from sklearn.impute import SimpleImputer

# Load all datasets and combine them
dataset_paths = [
    "datasets/extended_health_dataset.csv",
    "datasets/simulated_health_dataset.csv",
    "datasets/worker_safety_dataset.csv",
    "datasets/worker_safety_dataset_professional.csv",
    "datasets/worker_safety_dataset_with_health.csv",
    "datasets/worker_safety_large_dataset.csv"
]

dfs = [pd.read_csv(path) for path in dataset_paths]
df = pd.concat(dfs, ignore_index=True)

# Drop rows with invalid or missing labels
df = df[df['risk'].isin(['Safe', 'Danger'])].copy()

# Ensure required numeric columns exist
for col in ["hydration_level", "stress_index", "humidity"]:
    if col not in df.columns:
        df[col] = 0.5  # default mid-value

# Encode target labels
df['risk'] = df['risk'].astype(str)
le = LabelEncoder()
df['risk_label'] = le.fit_transform(df['risk'])

# Add fallback values for missing categorical columns
if 'shift_type' not in df.columns:
    df['shift_type'] = 'Day'  # Default value
if 'location' not in df.columns:
    df['location'] = 'ZoneA'  # Default value

# One-hot encode categorical variables
df = pd.get_dummies(df, columns=['shift_type', 'location'], drop_first=True)

# Feature columns
features = [
    "heart_rate", "body_temp", "ambient_temp",
    "hydration_level", "stress_index", "humidity"
] + [col for col in df.columns if col.startswith("shift_type_") or col.startswith("location_")]

X = df[features]
y = df["risk_label"]

# Handle missing values with imputer
imputer = SimpleImputer(strategy="mean")
X_imputed = imputer.fit_transform(X)

# Apply SMOTE
smote = SMOTE(random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_imputed, y)

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X_resampled, y_resampled, test_size=0.2, random_state=42)

# Train Random Forest model
model = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
model.fit(X_train, y_train)

# Predictions and evaluation
y_pred = model.predict(X_test)
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred, target_names=le.classes_))

# Confusion Matrix
conf_matrix = confusion_matrix(y_test, y_pred)
sns.heatmap(conf_matrix, annot=True, cmap="YlGnBu", fmt='d', xticklabels=le.classes_, yticklabels=le.classes_)
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.tight_layout()
plt.show()
