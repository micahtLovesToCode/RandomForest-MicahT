import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "Data/datasets/brazilian-malware/1Half.csv"

# Random forest hyperparameters
N_ESTIMATORS = 1000 #number of trees
MAX_FEATURES = "sqrt"
BOOTSTRAP = True
OOB_SCORE = True
N_JOBS = -1
SEED = 22 # control RNG

# Optional regularization hyperparameters
MAX_DEPTH = None 
MIN_SAMPLES_LEAF = 10
CCP_ALPHA = 0.0
MIN_IMPURITY_DECREASE = 0.0 # this and max depth may cause overfitting if too low

THRESHOLD = .3 # used for 'voting threshold' 
        #Should decrease false negatives at the cost of false positives, which for malware makes sense


def identify_data(csv1):
    """Inspect the first data row and identify numeric features in a CSV."""
    data = pd.read_csv(csv1)
    features = list(data.columns)
    numornot = [0] * len(features)

    if data.empty:
        print("Numerical features: []")
        print("Non-numerical features:", features)
        return numornot

    second_row = data.iloc[0]

    numerical_features = []
    non_numerical_features = []

    for i, feature in enumerate(features):
        if str(feature).strip().lower() == "label":
            numornot[i] = 2
            non_numerical_features.append(feature)
            continue

        value = second_row.iloc[i]
        if pd.api.types.is_number(value) and not isinstance(value, (bool, np.bool_)):
            numornot[i] = 1
            numerical_features.append(feature)
        else:
            non_numerical_features.append(feature)

    print("Numerical features:", numerical_features)
    print("Non-numerical features:", non_numerical_features)
    return numornot


def tabulate_data(csv1, numornot):
    """Build a matrix with the label in column 0 and numeric features after it."""
    data = pd.read_csv(csv1)
    if len(numornot) != len(data.columns):
        raise ValueError("numornot must contain one entry per CSV column")

    label_indices = [i for i, marker in enumerate(numornot) if marker == 2]
    if not label_indices:
        label_indices = [i for i, column in enumerate(data.columns)
                         if str(column).strip().lower() == "label"]
    if not label_indices:
        raise ValueError("CSV must contain a label column marked with 2")

    label_index = label_indices[0]
    feature_indices = [i for i, marker in enumerate(numornot) if marker == 1]

    # Initialize column 0 as zeros, then place the labels there.
    trainingMatrix = np.zeros((len(data), len(feature_indices) + 1), dtype=object)
    trainingMatrix[:, 0] = data.iloc[:, label_index].to_numpy()
    for output_index, input_index in enumerate(feature_indices, start=1):
        trainingMatrix[:, output_index] = data.iloc[:, input_index].to_numpy()

    return trainingMatrix


def train_data(trainingMatrix, SEED=SEED):
    """Fit and return a random forest classifier using column 0 as labels."""
    trainingMatrix = np.asarray(trainingMatrix)
    if trainingMatrix.ndim != 2 or trainingMatrix.shape[1] < 2:
        raise ValueError("trainingMatrix must have labels in column 0 and at least one feature column")
    if trainingMatrix.shape[0] == 0:
        raise ValueError("trainingMatrix must contain at least one row")

    labels = pd.Series(trainingMatrix[:, 0], copy=True)

    try:
        features = trainingMatrix[:, 1:].astype(np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError("All numeric feature columns must contain numeric values") from exc

    # Remove rows with missing labels and replace unusable feature values.
    valid_rows = labels.notna().to_numpy()
    labels = labels.iloc[valid_rows].to_numpy(dtype=np.int64)
    features = features[valid_rows]

    features = pd.DataFrame(features).replace([np.inf, -np.inf], np.nan)
    features = features.apply(lambda column: column.fillna(column.median()), axis=0)
    features = features.to_numpy(dtype=np.float64)

    # If every value in a feature is missing, its median is not available;
    # fall back to zero instead of passing NaN to scikit-learn.
    features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)

    if len(np.unique(labels)) < 2:
        raise ValueError("Training data must contain at least two distinct labels")
    if features.shape[0] == 0:
        raise ValueError("No rows remain after removing missing labels")

    print("Training random forest classifier...")
    model = RandomForestClassifier(
        n_estimators=N_ESTIMATORS,
        max_features=MAX_FEATURES,
        bootstrap=BOOTSTRAP,
        oob_score=OOB_SCORE,
        n_jobs=N_JOBS,
        random_state=SEED,
        max_depth=MAX_DEPTH,
        min_samples_leaf=MIN_SAMPLES_LEAF,
        ccp_alpha=CCP_ALPHA,
        min_impurity_decrease=MIN_IMPURITY_DECREASE,
    )
    model.fit(features, labels)
    print("Random forest training complete.")
    return model


def small_test(trainingMatrix, model, Threshold=THRESHOLD, SEED=SEED):
    """Test the model on a random bootstrap sample of 200 rows."""
    trainingMatrix = np.asarray(trainingMatrix)
    if trainingMatrix.ndim != 2 or trainingMatrix.shape[1] < 2:
        raise ValueError("trainingMatrix must have labels in column 0 and at least one feature column")
    if trainingMatrix.shape[0] == 0:
        raise ValueError("trainingMatrix must contain at least one row")

    rng = np.random.default_rng(SEED)
    sample_size = 200
    row_indices = rng.choice(trainingMatrix.shape[0], size=sample_size, replace=True)
    sample = trainingMatrix[row_indices]

    actual_labels = sample[:, 0]
    features = sample[:, 1:]
    probabilities = model.predict_proba(features)[:, 1]
    predicted_labels = (probabilities >= Threshold).astype(int)

    print("Threshold:", Threshold)
    print("First 20 probabilities:", probabilities[:20])
    print("First 20 predictions:", predicted_labels[:20])
    print("Total predicted malware:", np.sum(predicted_labels))



    labels = np.unique(np.concatenate((actual_labels, predicted_labels)))
    confusion_matrix = np.zeros((len(labels), len(labels)), dtype=int)
    label_indices = {label: i for i, label in enumerate(labels)}
    for actual, predicted in zip(actual_labels, predicted_labels):
        confusion_matrix[label_indices[actual], label_indices[predicted]] += 1

    print("Confusion matrix (rows = actual, columns = predicted):")
    print(confusion_matrix)
    print("Label order:", labels.tolist())

    if len(labels) == 2:
        positive = labels[1]
        negative = labels[0]
        tn = confusion_matrix[0, 0]
        fp = confusion_matrix[0, 1]
        fn = confusion_matrix[1, 0]
        tp = confusion_matrix[1, 1]
        print("Values explained:")
        print(f"  True negatives ({negative} predicted as {negative}): {tn}")
        print(f"  False positives ({negative} predicted as {positive}): {fp}")
        print(f"  False negatives ({positive} predicted as {negative}): {fn}")
        print(f"  True positives ({positive} predicted as {positive}): {tp}")
        print(f'  Percent Correct: {100*(tn+tp)/(tn+fn+tp+fp)}%')
        

    return confusion_matrix




def main():
    """Run the data identification, preparation, training, and test workflow."""
    numornot = identify_data(DATA_PATH)
    trainingMatrix = tabulate_data(DATA_PATH, numornot)

    print(trainingMatrix)
    print("Training matrix dimensions:", trainingMatrix.shape)

    model = train_data(trainingMatrix)
    small_test(trainingMatrix, model, THRESHOLD)
    print("Donezo mi amigo :)")




if __name__ == "__main__":
    main()


