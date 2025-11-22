import os
import joblib
import pandas as pd
import sys
sys.path.append("D:\\Disk_Scheduling_Simulator\\Disk_Scheduling_ML")
import dataset_preprocessing as dsp
import SchedulingAlgo as SA

MODEL_PATH = "Disk_Scheduling_ML/model/rf_model.pkl"
MODEL_COLS_PATH = "Disk_Scheduling_ML/model/model_columns.pkl"
LE_DIRECTION_PATH = "Disk_Scheduling_ML/model/le_direction.pkl"
LE_PATTERN_PATH = "Disk_Scheduling_ML/model/le_pattern.pkl"
LE_SEQUENTIAL_PATH = "Disk_Scheduling_ML/model/le_sequential.pkl"


# Load the trained model
def load_artifacts():
    if not os.path.isfile(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at '{MODEL_PATH}'")

    model = joblib.load(MODEL_PATH)

    if not os.path.isfile(MODEL_COLS_PATH):
        raise FileNotFoundError(f"Model columns file not found at '{MODEL_COLS_PATH}'. Save columns during training.")
    model_columns = joblib.load(MODEL_COLS_PATH)

    le_direction = None
    le_pattern = None
    le_sequential = None

    if os.path.isfile(LE_DIRECTION_PATH):
        le_direction = joblib.load(LE_DIRECTION_PATH)
    if os.path.isfile(LE_PATTERN_PATH):
        le_pattern = joblib.load(LE_PATTERN_PATH)
    if os.path.isfile(LE_SEQUENTIAL_PATH):
        le_sequential = joblib.load(LE_SEQUENTIAL_PATH)

    return model, model_columns, le_direction, le_pattern, le_sequential

# Load LadelEnncoders
def safe_label_transform(encoder, value, fallback=0):

    if encoder is None:
        return fallback

    classes = list(encoder.classes_)
    str_classes = [str(c) for c in classes]
    if str(value) in str_classes:
        try:
            encoded = int(encoder.transform([value])[0])
            return encoded
        except Exception:
            return fallback
    else:
        return fallback

# Preoare input to predict
def prepare_input_for_model(features_dict, model_columns, le_direction=None, le_pattern=None, le_sequential=None):
    df = pd.DataFrame([features_dict])

    if 'Direction' in df.columns and le_direction is not None:
        val = df.at[0, 'Direction']
        df['Direction_n'] = safe_label_transform(le_direction, val, fallback=0)
        df = df.drop(columns=['Direction'])

    if 'Pattern_Type' in df.columns and le_pattern is not None:
        val = df.at[0, 'Pattern_Type']
        df['Pattern_Type_n'] = safe_label_transform(le_pattern, val, fallback=0)
        df = df.drop(columns=['Pattern_Type'])

    if 'Is_Sequential' in df.columns and le_sequential is not None:
        val = df.at[0, 'Is_Sequential']
        df['Is_Sequential_n'] = safe_label_transform(le_sequential, val, fallback=0)
        df = df.drop(columns=['Is_Sequential'])

    df = df.fillna(0)
    # reindex acc. to the model column
    df_aligned = df.reindex(columns=model_columns, fill_value=0)

    return df_aligned


def run_predicted_algo(predicted_algo, head, requests, direction='right', disk_size=200):
    if predicted_algo == "FCFS":
        seq, seek = SA.fcfs(head, requests)
    elif predicted_algo == "SSTF":
        seq, seek = SA.sstf(head, requests)
    elif predicted_algo == "LOOK":
        seq, seek = SA.look(head, requests, direction)
    elif predicted_algo == "C_LOOK":
        seq, seek = SA.c_look(head, requests, direction)
    elif predicted_algo == "SCAN":
        seq, seek = SA.scan(head, requests, disk_size, direction)
    elif predicted_algo == "C_SCAN":
        seq, seek = SA.c_scan(head, requests, disk_size, direction)
    else:
        seq, seek = [], None

    return seq, seek


def predict_and_run(requests, head, direction='right', disk_size=200):
    
    model, model_columns, le_direction, le_pattern, le_sequential = load_artifacts()

    features = dsp.calculate_features(requests, head, disk_size)

    X_input = prepare_input_for_model(features, model_columns, le_direction=le_direction, le_pattern=le_pattern, le_sequential=le_sequential)

    predicted_algo = model.predict(X_input)[0]

    pred_seq, pred_seek = run_predicted_algo(predicted_algo, head, requests, direction, disk_size)

    # determine min and best list
    actual_algo = dsp.Best_Algo(requests, head, direction, disk_size)
    actual_seq, actual_seek = run_predicted_algo(actual_algo['Best Algorithm'], head, requests, direction, disk_size)

    # prepare final report
    report = {}
    report['Predicted_Algorithm'] = predicted_algo
    report['Predicted_Sequence'] = pred_seq
    report['Predicted_Seek_Time'] = pred_seek
    report['Actual_Best_Algorithm'] = actual_algo["Best Algorithm"]
    report['Actual_Sequence'] = actual_seq
    report['Actual_Seek_Time'] = actual_seek

    return report


if __name__ == "__main__":

    user_reqs = input("Enter requests separated by spaces: ").strip().split()
    requests = [int(x) for x in user_reqs]
    head = int(input("Enter head position: ").strip())
    direction = input("Enter direction: ").strip()

    out = predict_and_run(requests, head, direction)
    print("\nPredicted algorithm:", out['Predicted_Algorithm'])
    print("Predicted seek time:", out['Predicted_Seek_Time'])
    print("Predicted Sequence:", out['Predicted_Sequence'])
    print("Best algorithm:", out['Actual_Best_Algorithm'])
    print("Actual seek time:", out['Actual_Seek_Time'])
    print("Actual Sequence:", out['Actual_Sequence'])
