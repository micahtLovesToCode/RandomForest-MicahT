
import DataIdentifier as di


from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH1 = BASE_DIR / "Data/datasets/brazilian-malware/1Half.csv"
DATA_PATH2 = BASE_DIR / "Data/datasets/brazilian-malware/2Half.csv"

def main():
    threshold = float(input("Enter the threshold: "))
    seed = int(input("Enter the seed: "))
    numornot = di.identify_data(DATA_PATH1)
    trainingMatrix1 = di.tabulate_data(DATA_PATH1, numornot)
    trainingMatrix2 = di.tabulate_data(DATA_PATH2, numornot)
    model1 = di.train_data(trainingMatrix1, seed)
    ConfusionMatrix1 = di.small_test(trainingMatrix1, model1, threshold, seed)
    ConfusionMatrix2 = di.small_test(trainingMatrix2, model1, threshold, seed)

    tp1 = ConfusionMatrix1[1][1]
    tf1 = ConfusionMatrix1[0][1]
    np1 = ConfusionMatrix1[0][0]
    nf1 = ConfusionMatrix1[1][0]

    tp2 = ConfusionMatrix2[1][1]
    tf2 = ConfusionMatrix2[0][1]
    np2 = ConfusionMatrix2[0][0]
    nf2 = ConfusionMatrix2[1][0]

    print("\n\n\n\n")

    print(f"Training dataset: malware identified / total malware: {tp1}/{tp1+nf1}")
    print(f"Test dataset: malware identified / total malware: {tp2}/{tp2+nf2}")


if __name__ == "__main__":
    main()


