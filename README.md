This is my github repo

This project uses a Random Forest classifier to distinguish between malicious and benign software. It uses the the Brazilian Malware Dataset from this repo: https://github.com/fabriciojoc/ml-cybersecuritiy-course

This program is modular; hyperparameters are clearly labeled and many of the functions have customizable parameters. Threshold and Seed are user input, making it easy to compare performance for different values

There are 4 files in this repo:

BrazMalSplit.py splits the data, one half for training and the second for testing

DataIdentifier.py has all functions for the Random Forest. Most of the hyperparameters are passed as function parameters 

dataTester.py trains one model on the training dataset and trains another on the test dataset 

Brazilian-Malware.zip the raw dataset this was trained on. Its dimensions are roughly [50180, 23] although I only use half in training. 
