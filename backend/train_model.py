import os
from ml.data_generator import generate_and_train

if __name__ == "__main__":
    print("Pre-training ML model decoupled from API startup...")
    # Make sure we're in the right directory or the data paths are right.
    generate_and_train()
    print("Done! You can now start the API.")
