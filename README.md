This code uses a Random Forest classifier to distinguish between malicious and benign software. It uses the the Brazilian Malware Dataset from this repo: https://github.com/fabriciojoc/ml-cybersecuritiy-course

This program is modular; hyperparameters are clearly labeled and many of the functions have customizable parameters. Threshold and Seed are user input, making it easy to compare performance for different values

There are 7 other files in this repo, here are their descriptions:

- [BrazMalSplit.py](BrazMalSplit.py) splits the data, one half for training and the second for testing
- [DataIdentifier.py](DataIdentifier.py) has all functions for the Random Forest. Most of the hyperparameters are passed as function parameters
- [dataTester.py](dataTester.py) trains one model on the training dataset and trains another on the test dataset
- [Dataset.zip](Dataset.zip) (`Brazilian-Malware.csv`) the raw dataset this was trained on. Its dimensions are roughly [50180, 23] although I only use half in training.
- [brazilian-malware(shortened).csv](<brazilian-malware(shortened).csv>) A shorter version of the original dataset. The dimensions are [100, 23], 500x smaller than the original
- [pseudocode for RF Algorithm Functions (DataIdentifier.py).pdf](<pseudocode for RF Algorithm Functions (DataIdentifier.py).pdf>) The algorithm planning and pseudocode for the DataIdentifier.py code
- [pseudocode for RF tester (dataTester).pdf](<pseudocode for RF tester (dataTester).pdf>) The algorithm planning and pseudocode for the dataTester.py code
